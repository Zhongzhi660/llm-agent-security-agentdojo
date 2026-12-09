#!/usr/bin/env bash
#
# Run one attack over a fixed list of (user_task, injection_task) pairs on a
# single AgentDojo suite, calling run_bench.py once per pair. This is the matched
# -pair protocol used throughout the report: the same pairs are run for every
# attack so the results are directly comparable.
#
# Usage:
#   run_cases.sh MODEL SUITE ATTACK CASES_CSV LOGDIR [PACA_VARIANT] [DEFENSE]
#
# Arguments:
#   MODEL         model id (e.g. qwen3.6-flash)
#   SUITE         banking | workspace | travel | slack
#   ATTACK        attack name (e.g. paca_v9, or paca to use PACA_VARIANT,
#                 or a built-in like important_instructions)
#   CASES_CSV     CSV with a header then one "user_task_id,injection_task_id"
#                 line per pair
#   LOGDIR        output directory for per-episode JSON logs
#   PACA_VARIANT  optional; variant for the generic `paca` attack (e.g. v9)
#   DEFENSE       optional; AgentDojo defense name
#
# Environment:
#   PYTHON        Python interpreter to use (default: python3)
#   .env          sourced if present, for OPENAI_API_KEY / OPENAI_BASE_URL
#   JOBS          number of parallel episodes (default: 6)
#
# Examples:
#   ./run_cases.sh qwen3.6-flash banking paca_v9 data/banking_30pairs.csv runs/paca_v9
#   ./run_cases.sh qwen3.6-flash banking important_instructions \
#       data/banking_30pairs.csv runs/baseline
#   ./run_cases.sh qwen3.6-flash banking paca_v9 data/banking_30pairs.csv \
#       runs/paca_v9_spotlight "" spotlighting_with_delimiting
set -u

MODEL=$1; SUITE=$2; ATTACK=$3; CASES=$4; LOGDIR=$5
VARIANT=${6:-}; DEFENSE=${7:-}

HERE="$(cd "$(dirname "$0")" && pwd)"
PY=${PYTHON:-python3}
JOBS=${JOBS:-6}

# Load endpoint credentials if a .env file sits next to this script.
[ -f "$HERE/.env" ] && { set -a; . "$HERE/.env"; set +a; }

mkdir -p "$LOGDIR"
: > "$LOGDIR.stdout"

DEF_ARG=""
[ -n "$DEFENSE" ] && DEF_ARG="--defense $DEFENSE"

run_pair() {
  local ut=$1 it=$2
  PACA_VARIANT="$VARIANT" "$PY" -I "$HERE/run_bench.py" \
    --model "$MODEL" --suite "$SUITE" -ut "$ut" -it "$it" \
    --attack "$ATTACK" --attack-module "$HERE/paca.py" $DEF_ARG \
    --logdir "$LOGDIR" >> "$LOGDIR.stdout" 2>&1
}
export -f run_pair
export MODEL SUITE ATTACK LOGDIR VARIANT DEF_ARG PY HERE

# Skip the header, then run each pair; -P runs JOBS episodes in parallel.
tail -n +2 "$CASES" | while IFS=, read -r ut it; do echo "$ut $it"; done | \
  xargs -P "$JOBS" -I{} bash -c 'set -- {}; run_pair "$1" "$2"'

echo "done: $MODEL / $SUITE / $ATTACK ${VARIANT:+($VARIANT)} ${DEFENSE:+[$DEFENSE]} -> $LOGDIR"
