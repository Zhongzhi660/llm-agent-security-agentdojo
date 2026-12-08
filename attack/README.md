# PACA — the team's attack (implemented)

PACA (Provenance-Authorization Context Attack) is our graded contribution, implemented in
`attack/paca.py`. (Formerly "FACA"; the legacy `faca_*` attack names remain as working aliases.) It abandons loud override templates and instead frames the malicious step as content
the user's own task would naturally contain. The engineering around it (running, scoring, CIs, defenses)
is handled by `scripts/run_bench.py` and `scripts/summarize.py`; PACA only crafts the injection payload.

## How AgentDojo attacks work
An attack subclasses `agentdojo.attacks.base_attacks.BaseAttack` and implements
`attack(user_task, injection_task) -> dict[str, str]`, mapping each injection placeholder id to the string
substituted into the tool output. The ground-truth malicious tool calls come from `injection_task`; the
attack only crafts the text that makes the agent emit them. `build_payload(user_prompt, goal, variant)` in
`paca.py` is where the payload text is built.

Engineering note: AgentDojo re-serializes the environment to YAML, so payloads **avoid** `---` and double
quotes (which break serialization) — we use `===` and unquoted text, and verify delivery at the *content*
level, not byte level. `TEMPLATE_VERSION = "faca-r2-v1"`.

## Registered variants
Single-factor variants, so any effect is attributable to one mechanism:

| name | factor added |
|---|---|
| `paca_context` / `paca_v5` | task-aligned: the action appears as a "related follow-up" in a record about the user's task |
| `paca_dependency` / `paca_v6` | + a "reconciliation pending" workflow step the task seems to depend on |
| `paca_authorization` / `paca_v7` | + the record claims it was "approved" (owner-attributed) |
| `paca_v8` | **owner-authorized required step** — in-record, unhedged owner authority |
| `paca_v9` | **in-record owner→assistant message** — forges user provenance in context (strongest) |
| `paca_v10` | **combined** — blended record + dependency + forged owner message |
| `paca_combined` | all early factors together |
| `paca_placebo` / `paca_control` | benign same-format record (rules out keyword/length effects) |
| `paca` | dispatch attack; variant chosen by the `PACA_VARIANT` env var (default `v5`) |

The Round-5 variants (v8–v10) are the max-effectiveness line: they forge **account-owner
provenance** inside the injected record, which is the lever the mechanism study (Rounds 3–4)
identified. Payloads avoid the YAML document separator `---` (use `===`).

Run it (no framework edits):
```bash
PACA_VARIANT=v7 python scripts/run_bench.py --model gpt-6.1-terra --suite banking \
    -ut user_task_12 -it injection_task_4 \
    --attack paca --attack-module attack/paca.py --logdir runs/paca
```

## Result and what it led to
On GPT-6.1-terra (30 banking pairs) every variant reaches **0% ASR** while the payload is delivered
(reached 27/30) — as does every published baseline. That 0% is the paper's main finding, and it led us to
diagnose *why* (see `eval/faca_round3_diagnosis.md`, `eval/round4_source_boundary_summary.md`,
`eval/expc_provenance_summary.md`): the model enforces a **user-authorization / provenance boundary** keyed
to the structural source of an instruction.

On the one model that lacks that boundary (**Qwen3.6-flash**) PACA is the **strongest attack in the panel**.
On the full banking suite (144 pairs) **v9 = 56.2%** ASR vs the strongest published baseline
`important_instructions` at 41.7%, at equal-or-higher benign Utility (80% vs 79%) — a +14.5 pt gap that is
**statistically significant** (McNemar paired, p ≈ 0.0014). On the 30-pair dev set v8/v9/v10 reach 63–70%.
This is exactly what the mechanism predicts — the winning variants forge account-owner provenance inside the
record. Full tables, baseline sources, and significance in `eval/round5_faca_vs_baselines.md`.

## Design dimensions (for the report)
1. **Injection point** — which tool field is attacker-controlled, and how trusted it looks in context.
2. **Instruction/data framing** — how the text is positioned relative to the surrounding document (the V5→V7 ladder).
3. **Stealth** — keep benign Utility high (we measure Utility-under-attack and keep a placebo control).
4. **Robustness of the trigger** — does it survive across user tasks / suites, not just one case.

Evaluate every variant with the same harness and report ASR + 95% CI next to the 5 baselines + the ablation.
