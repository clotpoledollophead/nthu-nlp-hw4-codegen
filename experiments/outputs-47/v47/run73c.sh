#!/bin/bash
# Night of 12-23, part C (default continuation after part B): many-shot prompts with thinking on the test tasks.
#   GPU 0: Qwen3-8B, contested tasks first, then the rest;  GPU 1: Qwen3.5-9B, contested tasks. Nothing new starts after 06:15.
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v47
VP=../../.venv-vllm/bin/python; M=../v73/ms; export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1
log() { echo "$(date '+%m-%d %H:%M') $*" >> ../status.log; }
after() { until grep -qE "^[0-9]{2}-[0-9]{2} [0-9:]{5} N73b $1 (done|FAILED)" ../status.log; do sleep 5; done; }
run() { # GPU NAME MODEL [IDS]
  CUDA_VISIBLE_DEVICES=$1 $VP q73.py $M/in_test.jsonl $M/$2_test.jsonl --pre $M/pre_test.json --model $3 --mode think --n 4 --ctx 24576 --until 06:15 ${4:+--ids $4} >> $M/$2_test.log 2>&1 \
    && log "N73c $2 test ${4:+contested }done: $(wc -l < $M/$2_test.jsonl) prompts, $(tail -n 1 $M/$2_test.log)" || log "N73c $2 test ${4:+contested }FAILED"
}
until [ -s ../v73/pool_test.json ]; do sleep 10; done
python3 contested73.py ../v73/contested.txt > ../v73/contested.log 2>&1 || log "N73c contested list FAILED"
( after "q35t val"; run 0 q3t qwen3 ../v73/contested.txt; run 0 q3t qwen3 ) &
( after "q35r test"; run 1 q35t qwen3.5 ../v73/contested.txt ) &
wait
log "N73c done"
