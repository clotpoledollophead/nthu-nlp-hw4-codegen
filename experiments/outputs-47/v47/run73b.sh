#!/bin/bash
# Night of 12-23, part B: after part A's jobs on each GPU.
#   GPU 0: Qwen3.5-9B with thinking on the many-shot validation prompts (after Qwen3-8B's run)
#   GPU 1: plain-text many-shot continuation (ms73raw.py) for the three models, validation then test
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v47
VP=../../.venv-vllm/bin/python; export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1
log() { echo "$(date '+%m-%d %H:%M') $*" >> ../status.log; }
after() { until grep -qE "^[0-9]{2}-[0-9]{2} [0-9:]{5} N73a $1 (done|FAILED)" ../status.log; do sleep 5; done; }
run() { # GPU DIR NAME SET MODEL MODE N CTX
  local M=../v73/$2
  CUDA_VISIBLE_DEVICES=$1 $VP q73.py $M/in_$4.jsonl $M/$3_$4.jsonl --pre $M/pre_$4.json --model $5 --mode $6 --n $7 --ctx $8 --until 06:15 > $M/$3_$4.log 2>&1 \
    && log "N73b $3 $4 done: $(wc -l < $M/$3_$4.jsonl) prompts, $(tail -n 1 $M/$3_$4.log)" || log "N73b $3 $4 FAILED"
}
( after "q3t val"; bash run74.sh 0; run 0 ms q35t val qwen3.5 think 4 24576 ) &
( after "q3n val"; until [ -e ../v73v/ready ] || grep -qE "V73 FAILED" ../status.log; do sleep 5; done
  # V73's few step-7 checks: between part A's jobs is not possible, so they wait for the end of part A on GPU 1
  after "q35n test"
  if [ -e ../v73v/ready ]; then
    CUDA_VISIBLE_DEVICES=1 $VP q47.py ../v73v/q7_redo.jsonl ../v73v/q7_redo_out.jsonl --long > ../v73v/q7.log 2>&1 && echo ok > ../v73v/checked || log "V73 checks FAILED"
  fi
  run 1 ms q3n val qwen3 nothink 20 18432   # failed in part A (GPU memory still held by the stopped N73L process)
  run 1 raw c7r val 7b raw 20 24576
  run 1 raw q3r val qwen3 raw 20 24576
  run 1 raw q35r val qwen3.5 raw 20 24576
  run 1 raw c7r test 7b raw 20 24576
  run 1 raw q3r test qwen3 raw 20 24576
  run 1 raw q35r test qwen3.5 raw 20 24576 ) &
wait
log "N73b done"
