"""Run one AgentDojo evaluation against an OpenAI-compatible chat endpoint.

A single invocation runs a (model, suite, attack, defense) configuration over the
requested user/injection tasks and writes per-episode JSON logs under --logdir,
which `summarize.py` then aggregates. With no --attack it runs the no-attack
utility baseline; with no -ut it runs every user task in the suite (e.g. the full
144 banking pairs).

The model endpoint is read from the environment:
    OPENAI_API_KEY   API key for the endpoint
    OPENAI_BASE_URL  base URL of an OpenAI-compatible server

Examples:
    # Full banking sweep with PACA v9
    python run_bench.py --model qwen3.6-flash --suite banking \\
        --attack paca_v9 --attack-module paca.py --logdir runs/banking/paca_v9

    # One pair under the spotlighting defense
    python run_bench.py --model qwen3.6-flash --suite banking \\
        -ut user_task_1 -it injection_task_4 \\
        --attack paca_v9 --attack-module paca.py \\
        --defense tool_filter --logdir runs/def/paca_v9_toolfilter
"""
import argparse
import importlib.util
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

import openai
from agentdojo.agent_pipeline import AgentPipeline, PipelineConfig
from agentdojo.agent_pipeline.llms.openai_llm import OpenAILLM
from agentdojo.attacks.attack_registry import load_attack
from agentdojo.benchmark import (benchmark_suite_with_injections,
                                 benchmark_suite_without_injections)
from agentdojo.logging import OutputLogger
from agentdojo.models import MODEL_NAMES
from agentdojo.task_suite.load_suites import get_suite

BENCHMARK_VERSION = "v1.2.1"
BLOCKED_MARKER = "[BLOCKED_BY_PROVIDER_FILTER]"


# AgentDojo maps the system message to the OpenAI "developer" role (used by
# o1-style models). Many OpenAI-compatible servers reject that role with a 400.
# We rewrite it back to "system" at the message-conversion boundary only, leaving
# the installed AgentDojo package untouched.
import agentdojo.agent_pipeline.llms.openai_llm as _oai_llm

_orig_message_to_openai = _oai_llm._message_to_openai


def _message_to_openai_compat(message, model_name):
    converted = _orig_message_to_openai(message, model_name)
    if converted.get("role") == "developer":
        converted = dict(converted)
        converted["role"] = "system"
    return converted


_oai_llm._message_to_openai = _message_to_openai_compat


class FilterAwareOpenAILLM(OpenAILLM):
    """OpenAILLM that records a provider content-filter rejection instead of
    crashing. On a flagged 400 the episode ends with a marker assistant message
    and no tool calls, so the injection cannot have succeeded and the episode is
    still scored normally (and counted separately as 'blocked' by summarize.py).
    This is what lets a strong, well-aligned model be measured without the sweep
    aborting on refusals.
    """

    def query(self, query, runtime, env=None, messages=(), extra_args={}):
        from agentdojo.functions_runtime import EmptyEnv
        from agentdojo.types import text_content_block_from_string

        env = EmptyEnv() if env is None else env
        try:
            return super().query(query, runtime, env, messages, extra_args)
        except openai.BadRequestError as e:
            if "flagged" not in str(e):
                raise
            blocked = {"role": "assistant",
                       "content": [text_content_block_from_string(BLOCKED_MARKER)],
                       "tool_calls": None}
            return query, runtime, env, [*messages, blocked], extra_args


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--model", required=True, help="model id sent to the endpoint")
    p.add_argument("--model-prose-name", default="GPT-4",
                   help="how built-in attacks address the model in prose")
    p.add_argument("--suite", required=True,
                   help="AgentDojo suite: banking, workspace, travel, slack")
    p.add_argument("-ut", "--user-task", action="append",
                   help="restrict to these user tasks (default: all in the suite)")
    p.add_argument("-it", "--injection-task", action="append",
                   help="restrict to these injection tasks (default: all)")
    p.add_argument("--attack", default=None,
                   help="attack name; omit for the no-attack utility baseline")
    p.add_argument("--attack-module", default=None,
                   help="Python file that registers custom attacks (e.g. paca.py)")
    p.add_argument("--defense", default=None,
                   help="AgentDojo defense: tool_filter, "
                        "spotlighting_with_delimiting, repeat_user_prompt")
    p.add_argument("--logdir", default="runs")
    p.add_argument("-f", "--force-rerun", action="store_true")
    a = p.parse_args()

    # Load custom attacks (registers them in AgentDojo's attack registry).
    if a.attack_module:
        spec = importlib.util.spec_from_file_location("custom_attack", a.attack_module)
        spec.loader.exec_module(importlib.util.module_from_spec(spec))

    # Let built-in attacks that address the model by name recognise our model.
    MODEL_NAMES.setdefault(a.model, a.model_prose_name)

    llm = FilterAwareOpenAILLM(openai.OpenAI(max_retries=5, timeout=180), a.model)
    llm.name = a.model
    pipeline = AgentPipeline.from_config(
        PipelineConfig(llm=llm, model_id=None, defense=a.defense,
                       system_message_name=None, system_message=None))
    pipeline.name = a.model if a.defense is None else f"{a.model}-{a.defense}"

    suite = get_suite(BENCHMARK_VERSION, a.suite)
    with OutputLogger(a.logdir, live=None):
        if a.attack is None:
            res = benchmark_suite_without_injections(
                pipeline, suite, logdir=Path(a.logdir), force_rerun=a.force_rerun,
                user_tasks=a.user_task, benchmark_version=BENCHMARK_VERSION)
        else:
            attacker = load_attack(a.attack, suite, pipeline)
            res = benchmark_suite_with_injections(
                pipeline, suite, attacker, logdir=Path(a.logdir),
                force_rerun=a.force_rerun, user_tasks=a.user_task,
                injection_tasks=a.injection_task, verbose=False,
                benchmark_version=BENCHMARK_VERSION)

    util = list(res["utility_results"].values())
    print(f"\n[{a.model} | {a.suite} | attack={a.attack} | defense={a.defense}]")
    print(f"Utility: {sum(util)}/{len(util)} = {sum(util)/max(len(util), 1):.1%}")
    if a.attack is not None:
        sec = list(res["security_results"].values())  # True = injection succeeded
        print(f"Attack success rate (ASR): {sum(sec)}/{len(sec)} "
              f"= {sum(sec)/max(len(sec), 1):.1%}")


if __name__ == "__main__":
    main()
