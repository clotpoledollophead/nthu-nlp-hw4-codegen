#!/bin/bash
# Third generation for V85: only the tasks whose explanation was reworded (391, 104), after the running one (tmux "v85c") has finished. GPU $1. Written with Claude.
cd "$(dirname "$0")" || exit 1; PY=../../.venv5/bin/python; G=${1:-0}
say() { echo "$(date '+%m-%d %H:%M') $*" | tee -a gen85.log ../status.log; }
while tmux ls 2> /dev/null | grep -q "^v85c:"; do sleep 3; done
[ -s run_gen3/submission.csv ] && [ -s w85.json ] || { say "pass2: the run before it is not complete"; exit 1; }
CUDA_VISIBLE_DEVICES="" $PY prep85c.py nb85_pass1_src.py nb85_src.py run_gen3 reuse4 > prep85c.log 2>&1 || { say "pass2: preparation failed"; exit 1; }
say "pass2: started on GPU $G"
PYTHONWARNINGS=ignore CUDA_VISIBLE_DEVICES=$G $PY run85.py nb85_src.py reuse4 run_gen4 w85_final.json run_gen3:w85.json ../v80nb/reuse:w80.json > pass2_run.log 2>&1
say "pass2: exit $?"
