#!/bin/bash
# Second generation for V85 (all rules became prompts): waits for the first run (tmux session "v85"), then answers the changed prompts on GPU $1. Written with Claude.
cd "$(dirname "$0")" || exit 1; PY=../../.venv5/bin/python; G=${1:-0}
say() { echo "$(date '+%m-%d %H:%M') $*" | tee -a gen85.log ../status.log; }
until grep -q "gen85: notebook exit" gen85.log; do sleep 3; done
CUDA_VISIBLE_DEVICES="" $PY prep85b.py > prep85b_check.log 2>&1 || { say "gen85b: preparation failed"; exit 1; }
say "gen85b: started on GPU $G"
PYTHONWARNINGS=ignore CUDA_VISIBLE_DEVICES=$G $PY run85.py nb85_src.py reuse2 run_gen3 w85.json ../v80nb/reuse:w80.json > gen85b_run.log 2>&1
say "gen85b: exit $?"
