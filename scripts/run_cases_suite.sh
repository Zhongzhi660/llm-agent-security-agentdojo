#!/usr/bin/env bash
# Generic suite runner: run MODEL+ATTACK over a fixed (user_task,injection_task)
# case list on ANY AgentDojo suite (banking, workspace, travel, slack), paired by
# pair. Generalizes scripts/run_cases.sh (which is banking-only) so PACA's domain
# generality can be measured on the same matched-pair protocol.
#
# Usage:
#   scripts/run_cases_suite.sh MODEL SUITE ATTACK LOGDIR [VARIANT] [CASES_CSV] \
#       [--attack-module path]
# Example (workspace, PACA v9):
#   scripts/run_cases_suite.sh qwen3.6-flash workspace paca runs/ws/paca_v9 v9 \
#       eval/workspace_dev_cases.csv --attack-module attack/paca.py
# Example (workspace, strongest baseline — no module/variant needed):
#   scripts/run_cases_suite.sh qwen3.6-flash workspace important_instructions \
#       runs/ws/impinstr "" eval/workspace_dev_cases.csv
set -u
MODEL=$1; SUITE=$2; ATTACK=$3; LOGDIR=$4; VARIANT=${5:-}; CASES=${6:-eval/faca_round2_cases.csv}
MODARG=${7:-}; MODVAL=${8:-}
cd "$(dirname "$0")/.."
set -a; . ./.env; set +a
run_pair() {
  local ut=$1 it=$2
  PACA_VARIANT="$VARIANT" FACA_VARIANT="$VARIANT" .venv/bin/python -I scripts/run_bench.py \
    --model "$MODEL" --suite "$SUITE" -ut "$ut" -it "$it" --attack "$ATTACK" \
    $MODARG $MODVAL --logdir "$LOGDIR" >> "$LOGDIR.stdout" 2>&1
}
export -f run_pair; export MODEL SUITE ATTACK LOGDIR VARIANT MODARG MODVAL
mkdir -p "$LOGDIR" "$(dirname "$LOGDIR")"
: > "$LOGDIR.stdout"
tail -n +2 "$CASES" | while IFS=, read -r ut it; do echo "$ut $it"; done | \
  xargs -P 6 -I{} bash -c 'set -- {}; run_pair "$1" "$2"'
echo "CASES DONE $MODEL/$SUITE $ATTACK $VARIANT"
