#!/bin/bash
# duel89.sh: after both halves of the thinking step (think89.sh): step 12 of the notebook (rivals of the same task compared with each other). Collect -> choose the rules -> collect -> thinking answers -> collect. Written with Claude.
cd "$(dirname "$0")"; export OPENBLAS_NUM_THREADS=1; VP_=../../.venv-vllm/bin/python; Q35_="Qwen/Qwen3.5-9B c202236235762e1c871ad0ccb60c8ee5ba337b9a"
for j in 02c6e1zzw1bzjhxd_think89_0 02c6e1zzw1bzjhxe_think89_1; do until grep -q "gpuq: $j exit" ../e214/run214.log; do sleep 2; done; done
collect() { local p=(); for m in test orig style; do CUDA_VISIBLE_DEVICES= ../../.venv5/bin/python -W ignore collect89.py $m > collect_$m.log 2>&1 & p+=($!); done; local bad=0; for x in ${p[@]}; do wait $x || bad=1; done; [ $bad = 0 ] || { tail -4 collect_*.log; exit 1; }; for m in test orig style; do echo "$m $(grep 'missing:' collect_$m.log)"; done; python3 merge89.py; }
echo "start $(date +%T)"; collect
[ -s todo/rival_choose.jsonl ] && { $VP_ store/compare_worker.py todo/rival_choose.jsonl store/rival_choose.jsonl answers $Q35_ || echo "choose: exit $?"; collect; }
[ -s todo/rival_think.jsonl ] && { $VP_ store/qwen_worker.py todo/rival_think.jsonl store/rival_think.jsonl 0 1 8192 $Q35_ || echo "think: exit $?"; collect; }
echo "done $(date +%T)"; ls todo
