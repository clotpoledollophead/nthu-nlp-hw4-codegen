#!/bin/bash
# After V85's last pass (tmux "v85d"): V86 (V85 without the agreement rule and without the camel-case explanation), then the repeat of the search prompt with another seed. GPU $1. Written with Claude.
cd "$(dirname "$0")" || exit 1; R=$(cd ../..; pwd); PY=$R/.venv5/bin/python; G=${1:-0}
say() { echo "$(date '+%m-%d %H:%M') $*" | tee -a gen85.log ../status.log; }
while tmux ls 2> /dev/null | grep -q "^v85d:"; do sleep 3; done
if [ -s run_gen4/submission.csv ] && [ -s w85_final.json ]; then
  $PY prep86.py > prep86.log 2>&1 || { say "pass86: preparation failed"; exit 1; }
  say "pass86: V86 started on GPU $G"
  PYTHONWARNINGS=ignore CUDA_VISIBLE_DEVICES=$G $PY run85.py nb86_src.py reuse86 run_gen86 w86.json run_gen4:w85_final.json run_gen3:w85.json ../v80nb/reuse:w80.json > pass86_run.log 2>&1
  say "pass86: V86 exit $?"
else say "pass86: V85 is not complete, V86 skipped"; fi
say "stab85: search prompt with seed 2027 started on GPU $G"
CUDA_VISIBLE_DEVICES=$G $R/.venv-vllm/bin/python stab/worker.py stab/in.jsonl stab/out.jsonl 0 1 9216 Qwen/Qwen3-8B b968826d9c46dd6066d109eabc6255188de91218 > stab/worker.log 2>&1
say "stab85: exit $?"
CUDA_VISIBLE_DEVICES="" $PY stab85.py eval 2>&1 | grep -v "^Loaded\|^Reworded\|^Reusing\|wording fixes match" > stab/result.txt; say "stab85: all done"
