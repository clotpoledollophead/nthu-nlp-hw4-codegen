#!/bin/bash
# fill89.sh ROUNDS: collect the saved answers, answer the missing prompts with the notebook's own workers, and repeat (the choice of the rules decides the next prompts). Run by the queue with VP, PY, Q35, Q3 set. Written with Claude.
cd "$(dirname "$0")"; export OPENBLAS_NUM_THREADS=1; VP_=../../.venv-vllm/bin/python; Q35_="Qwen/Qwen3.5-9B c202236235762e1c871ad0ccb60c8ee5ba337b9a"; Q3_="Qwen/Qwen3-8B b968826d9c46dd6066d109eabc6255188de91218"
for round in $(seq 1 ${1:-4}); do
  CUDA_VISIBLE_DEVICES= ../../.venv5/bin/python -W ignore collect89.py > fill89_$round.log 2>&1 || { tail -5 fill89_$round.log; exit 1; }; grep "missing:" fill89_$round.log; ls todo/*.jsonl > /dev/null 2>&1 || break
  for n in ${ONLY:-choose with_rules without_rules reverse plain_qwen35 plain_qwen3 think}; do [ -s todo/$n.jsonl ] || continue; m=$Q35_; [ $n = plain_qwen3 ] && m=$Q3_
    case $n in choose) k=answers;; with_rules|without_rules) k=verdicts;; reverse) k=reverse;; plain*) k=plain;; think) k=think;; esac
    if [ $k = think ]; then [ "$round" -ge 3 ] && $VP_ store/qwen_worker.py todo/$n.jsonl store/$n.jsonl 0 1 8192 $m; else $VP_ store/compare_worker.py todo/$n.jsonl store/$n.jsonl $k $m; fi
  done
done
CUDA_VISIBLE_DEVICES= ../../.venv5/bin/python -W ignore collect89.py > collect89.log 2>&1; grep "missing:" collect89.log
