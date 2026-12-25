#!/bin/bash
# E406: the judge chooses the rules after seeing up to four of the differing calls (short descriptions); then the quick comparison with these rules. Practice set (filtered) and labelled tasks. Written with Claude.
cd "$(dirname "$0")/../v89nb"; export OPENBLAS_NUM_THREADS=1 TAG=_c6 SRC=../e406/src406.py
collect() { local p=(); for m in short2 orig; do CUDA_VISIBLE_DEVICES= ../../.venv5/bin/python -W ignore collect89.py $m > cache/log_c6_$m.log 2>&1 & p+=($!); done; local bad=0; for x in ${p[@]}; do wait $x || bad=1; done; [ $bad = 0 ] || { tail -n 4 cache/log_c6_short2.log; exit 1; }; for m in short2 orig; do echo "$m $(grep 'missing:' cache/log_c6_$m.log)"; done; }
for s in "choose answers" "with_rules verdicts" "without_rules verdicts"; do set -- $s; echo "$1 $(date +%T)"; collect; python3 ../e406/ask406.py _c6 $1 "short2 orig" todo_c6/$1.jsonl; [ -s todo_c6/$1.jsonl ] || continue
  ../../.venv-vllm/bin/python store/compare_worker.py todo_c6/$1.jsonl store/$1@_c6.jsonl $2 Qwen/Qwen3.5-9B c202236235762e1c871ad0ccb60c8ee5ba337b9a || exit 1; done; collect; echo "done $(date +%T)"
