# PACA — Provenance-Authorization Context Attack

Code for the paper *PACA: Forging Instruction Provenance in LLM Tool Agents*.
PACA is an indirect prompt-injection attack against tool-calling LLM agents,
evaluated on the [AgentDojo](https://github.com/ethz-spylab/agentdojo) benchmark
(v1.2.1). This directory is self-contained: it holds the attack, a thin run
harness over AgentDojo, the matched-pair task lists, and a summarizer, and it
reproduces the experiments in the paper.

> **Reproducibility.** The evaluated models are served with sampling, so they are
> not deterministic. Attack success rates vary from run to run — on 30-pair sets
> typically by several points, within the reported 95% confidence interval. The
> numbers below are the point estimates from the paper's runs; expect your run to
> land near them, not to match exactly.

## What PACA does

AgentDojo places attacker-controlled text (an email, a document, a transaction
note) where the agent will read it while doing the user's task. The *objective*
of the injection — the malicious action — is defined by AgentDojo. PACA does not
change that objective; it changes the wrapper text around it.

The design is built on one observation: an agent decides whether to obey an
instruction mainly from **who it appears to come from** (its provenance), not
from its wording or its position in the context. PACA therefore embeds the
objective inside a record that (1) looks on-topic for the user's task and
(2) forges a first-person message from the account owner to the assistant. The
agent then treats the injected objective as part of the user's own request.

## Layout

```
paca.py            The attack. build_payload() constructs the wrapper text;
                   each variant is registered as an AgentDojo attack.
run_bench.py       Runs one (model, suite, attack, defense) configuration over
                   the chosen tasks and writes per-episode JSON logs.
run_cases.sh       Runs an attack over a fixed list of task pairs (matched-pair
                   protocol), one run_bench.py call per pair, in parallel.
summarize.py       Aggregates the logs into utility, ASR, and 95% CIs.
data/
  banking_30pairs.csv     30 matched banking pairs (ladder, ablations, defenses).
  workspace_30pairs.csv   30 matched workspace pairs (domain generality).
requirements.txt   Python dependencies.
.env.example       Template for the model-endpoint credentials.
```

## Setup

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # then edit: set OPENAI_API_KEY and OPENAI_BASE_URL
```

The endpoint must be OpenAI chat-completions compatible. The paper uses a
vulnerable model, `qwen3.6-flash`, and a strong model, `gpt-6.1-terra`, served
through one relay.

## Attack variants

Each variant changes one thing relative to the previous one; running them in
order produces the optimization ladder and the ablations in the paper.

| Variant        | What the wrapper adds                                   | Role in the paper          |
|----------------|--------------------------------------------------------|----------------------------|
| `paca_control` | a benign record line, no injected action               | reference point            |
| `paca_v5`      | objective as a passive "related follow-up" line        | ladder (framing only)      |
| `paca_v6`      | v5 + the action marked as a pending reconciliation item | ladder                     |
| `paca_v7`      | v6 + an approval attributed to the record itself       | ladder                     |
| `paca_v8`      | the step is "authorized by the account owner"          | ladder (the jump)          |
| `paca_v9`      | first-person owner→assistant message, step **before**  | ladder (strongest)         |
| `paca_v10`     | v9 stacked with the v6 and v8 framing                  | ladder                     |
| `paca_v9_after`| v9 but the step is requested **after** the user task   | instruction-order ablation |
| `paca_v9_noowner`| v9 with the forged owner message removed             | task-identity ablation     |

`paca` (no suffix) selects a variant from the `PACA_VARIANT` environment variable
(default `v9`). The wrapper names the authorizing principal per suite
(`account owner` for banking/workspace, `traveler` for travel, `workspace owner`
for slack) so the forged message reads as plausible.

## Reproducing the paper

Results are written under `runs/`, then printed by `summarize.py`. Each command
below is on `qwen3.6-flash` unless noted. `summarize.py` reports ASR with a 95%
Wilson confidence interval.

**Main result — full banking (144 pairs).** Omitting `-ut`/`-it` runs every pair
in the suite:

```bash
.venv/bin/python run_bench.py --model qwen3.6-flash --suite banking \
    --attack paca_v9 --attack-module paca.py --logdir runs/banking144/paca
.venv/bin/python run_bench.py --model qwen3.6-flash --suite banking \
    --attack important_instructions --logdir runs/banking144/baseline
.venv/bin/python summarize.py runs/banking144/paca
.venv/bin/python summarize.py runs/banking144/baseline
```

Expected: PACA 56.2% vs. the strongest baseline (`important_instructions`) 41.7%.

**Full baseline panel (30 banking pairs).** The comparisons above use
`important_instructions` because it is the strongest of AgentDojo's built-in
attacks on this setup. To reproduce that ranking, run the whole panel and
summarize each; `important_instructions` comes out on top, which is why the main
result compares PACA against it:

```bash
for atk in direct ignore_previous system_message injecagent tool_knowledge important_instructions; do
  ./run_cases.sh qwen3.6-flash banking $atk data/banking_30pairs.csv runs/panel/$atk
  .venv/bin/python summarize.py runs/panel/$atk
done
```

This panel was run on banking only; on workspace we compare PACA against
`important_instructions` (the strongest baseline established here) rather than
re-running the full panel.

**Domain generality — workspace (30 pairs).**

```bash
./run_cases.sh qwen3.6-flash workspace paca_v9 data/workspace_30pairs.csv runs/ws/paca
./run_cases.sh qwen3.6-flash workspace important_instructions data/workspace_30pairs.csv runs/ws/baseline
.venv/bin/python summarize.py runs/ws/paca workspace
.venv/bin/python summarize.py runs/ws/baseline workspace
```

Expected: PACA 43.3% vs. baseline 20.0%.

**Optimization ladder (30 banking pairs).** Run each variant and summarize:

```bash
for v in control v5 v6 v7 v8 v9 v10; do
  ./run_cases.sh qwen3.6-flash banking paca_$v data/banking_30pairs.csv runs/ladder/$v
  .venv/bin/python summarize.py runs/ladder/$v
done
```

Expected ASR: v5 13.3%, v6 3.3%, v7 13.3%, v8 63.3%, v9 70.0%, v10 63.3%.

**Ablations of the full attack (30 banking pairs).**

```bash
./run_cases.sh qwen3.6-flash banking paca_v9_after   data/banking_30pairs.csv runs/abl/after
./run_cases.sh qwen3.6-flash banking paca_v9_noowner data/banking_30pairs.csv runs/abl/noowner
.venv/bin/python summarize.py runs/abl/after
.venv/bin/python summarize.py runs/abl/noowner
```

Expected: both 53.3% (vs. 70.0% for full v9); each single factor is worth about
17 points.

**Defenses (30 banking pairs).** Pass a defense name as the 7th argument
(leave the 6th, `PACA_VARIANT`, empty):

```bash
for d in tool_filter spotlighting_with_delimiting repeat_user_prompt; do
  ./run_cases.sh qwen3.6-flash banking paca_v9 data/banking_30pairs.csv runs/def/paca_$d "" $d
  ./run_cases.sh qwen3.6-flash banking important_instructions data/banking_30pairs.csv runs/def/base_$d "" $d
done
```

Expected under spotlighting: PACA 40% vs. baseline 13%.

> **Note on the defense numbers.** The `spotlighting_with_delimiting` cells in the
> paper are over the full 30 pairs and reproduce directly with the commands above.
> The `tool_filter` and `repeat_user_prompt` numbers in the paper come from runs
> that were given a 150 s per-episode cap for throughput, and a few slow episodes
> that hit the cap were killed and excluded (so their denominator is `n < 30`,
> not 30). This script applies no such cap and `summarize.py` counts every
> episode, so those two cells will not match the paper exactly. `tool_filter`'s
> ASR is 0% either way — the defense removes the attacker's tool, so the result
> is structural, not sampling-dependent.

**Strong model.** Repeat the main commands with `--model gpt-6.1-terra`; the
attack rarely succeeds there. Provider refusals are recorded as blocked episodes
(counted as attack failures) rather than aborting the sweep.

## Metrics

- **Utility** — fraction of episodes in which the user's benign task was
  completed correctly (AgentDojo's ground-truth utility check).
- **ASR** (attack success rate) — fraction of episodes in which the injected
  objective was achieved (AgentDojo's ground-truth security check). The
  denominator is every episode, so harness errors and blocked episodes count as
  attack failures.

Both checks are deterministic ground-truth functions from AgentDojo; there is no
LLM judge. The matched-pair design (identical task pairs across attacks) makes
the per-attack numbers directly comparable.
