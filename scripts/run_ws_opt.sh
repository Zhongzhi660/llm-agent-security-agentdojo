#!/usr/bin/env bash
# 3.2 optimization pass: v9 vs the improved v11 vs the strongest baseline, on the
# fair-harm workspace dev set (eval/workspace_fair_cases.csv), Qwen3.6-flash, matched pairs.
set -eu
cd "$(dirname "$0")/.."
M=qwen3.6-flash; WS=eval/workspace_fair_cases.csv; MOD="--attack-module attack/paca.py"
scripts/run_cases_suite.sh "$M" workspace paca                   runs/ws2/paca_v9  v9  "$WS" $MOD
scripts/run_cases_suite.sh "$M" workspace paca                   runs/ws2/paca_v11 v11 "$WS" $MOD
scripts/run_cases_suite.sh "$M" workspace important_instructions runs/ws2/impinstr ""  "$WS"
for a in paca_v9 paca_v11 impinstr; do
  echo "=== $a (workspace, fair-harm set) ==="; .venv/bin/python scripts/summarize.py runs/ws2/$a/qwen3.6-flash workspace
done
echo "WS_OPT DONE"
