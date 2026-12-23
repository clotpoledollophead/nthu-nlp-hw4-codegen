#!/bin/bash
# fill89.sh ROUNDS: collect the saved answers (test and the two labelled sets), answer the missing prompts with the notebook's own workers, and repeat (the choice of the rules decides the next prompts). The thinking prompts
# are only written down (todo/think.jsonl, then the file think_ready); think89.sh answers them on both GPUs. Env: PLAIN = none: leave the plain completions to other jobs; MODES = test orig style. Written with Claude.
cd "$(dirname "$0")"; export OPENBLAS_NUM_THREADS=1; VP_=../../.venv-vllm/bin/python; Q35_="Qwen/Qwen3.5-9B c202236235762e1c871ad0ccb60c8ee5ba337b9a"; Q3_="Qwen/Qwen3-8B b968826d9c46dd6066d109eabc6255188de91218"; C7_="Qwen/Qwen2.5-Coder-7B-Instruct c03e6d358207e414f1eca0bb1891e29f1db0e242"; MODES=${MODES:-test orig style}
collect() { local p=(); for m in $MODES; do CUDA_VISIBLE_DEVICES= ../../.venv5/bin/python -W ignore collect89.py $m > collect_$m.log 2>&1 & p+=($!); done; local bad=0; for x in ${p[@]}; do wait $x || bad=1; done; [ $bad = 0 ] || { tail -4 collect_*.log; exit 1; }; for m in $MODES; do echo "$m $(grep 'missing:' collect_$m.log)"; done; python3 merge89.py; }
PLAIN_="plain plain_qwen35 plain_qwen3"; [ "$PLAIN" = none ] && PLAIN_=""
for round in $(seq 1 ${1:-3}); do
  echo "round $round $(date +%T)"; collect; n_=0
  L_="with_rules without_rules reverse"; [ -s todo/choose.jsonl ] && L_="choose reverse"  # the choice of the rules decides which comparison prompts are needed
  for n in $PLAIN_ $L_; do [ -s todo/$n.jsonl ] || continue; n_=1; m=$Q35_; case $n in plain_qwen3) m=$Q3_;; plain) m=$C7_;; esac
    case $n in choose) k=answers;; with_rules|without_rules) k=verdicts;; reverse) k=reverse;; plain*) k=plain;; esac; $VP_ store/compare_worker.py todo/$n.jsonl store/$n.jsonl $k $m || echo "worker $n: exit $?"
  done; [ $n_ = 1 ] || break
done
collect; touch think_ready; echo "ready for the thinking step $(date +%T)"
