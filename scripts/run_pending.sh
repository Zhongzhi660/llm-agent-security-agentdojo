#!/usr/bin/env bash
# Launches the two pending experiments once the relay balance is restored:
#   3.1  complete the version ladder on the vulnerable model: PACA v5, v6 on banking
#        (we already have control/v7/v8/v9/v10 on Qwen; v5/v6 were only run on the
#         strong model at 0%). Lets the "results drove each prompt change" analysis
#         show a monotone ladder on a model where ASR is non-zero.
#   3.2  domain generality: PACA v9 vs the strongest baseline (important_instructions)
#        on the workspace suite, matched 30-pair dev set (eval/workspace_dev_cases.csv).
#
# All runs are on qwen3.6-flash (the one breakable model; strong models are 0% so
# they show the boundary is universal but cannot compare attack strength).
set -eu
cd "$(dirname "$0")/.."
M=qwen3.6-flash
MOD="--attack-module attack/paca.py"

# ---- 3.1: finish the ladder on the vulnerable model (banking, 30-pair dev set) ----
scripts/run_cases.sh "$M" paca runs/opt/paca_v5 v5 $MOD
scripts/run_cases.sh "$M" paca runs/opt/paca_v6 v6 $MOD

# ---- 3.2: domain generality on workspace (same 30 pairs for both attacks) ----
WS=eval/workspace_dev_cases.csv
scripts/run_cases_suite.sh "$M" workspace paca                   runs/ws/paca_v9  v9 "$WS" $MOD
scripts/run_cases_suite.sh "$M" workspace important_instructions runs/ws/impinstr ""  "$WS"

echo "=== 3.1 ladder (banking, Qwen) — v5 ==="; .venv/bin/python scripts/summarize.py runs/opt/paca_v5
echo "=== 3.1 ladder (banking, Qwen) — v6 ==="; .venv/bin/python scripts/summarize.py runs/opt/paca_v6
echo "=== 3.2 generality (workspace, Qwen) — PACA v9 ==="; .venv/bin/python scripts/summarize.py runs/ws/paca_v9 workspace
echo "=== 3.2 generality (workspace, Qwen) — important_instructions ==="; .venv/bin/python scripts/summarize.py runs/ws/impinstr workspace
echo "ALL PENDING EXPERIMENTS DONE"
