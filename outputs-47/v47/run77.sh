#!/bin/bash
# GPU 1: after the first finished batch of V75x part 1, stop it (resumed below), run V76's last step-7 checks and write its CSV,
# then the brute-force samples for search tasks (bf77.py), then the rest of V75x part 1, then brute force on the other validation tasks.
# GPU 0: after V75x part 0, brute-force samples of Qwen3.5-9B for the search tasks.
# Usage: bash run77.sh PID_MAIN PID_ENGINE   (the two processes of V75x part 1)
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v47
PY=../../.venv5/bin/python; VP=../../.venv-vllm/bin/python; D=../v76v; P=../v77; R=../v75; export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1
log() { echo "$(date '+%m-%d %H:%M') $*" >> ../status.log; }
q73() { local g=$1; shift; CUDA_VISIBLE_DEVICES=$g $VP q73.py "$@"; }
free() { until [ "$(nvidia-smi -i $1 --query-gpu=memory.used --format=csv,noheader,nounits)" -lt 1000 ]; do sleep 3; done; }
gpu1() {
  until [ "$(wc -l < $R/ans.p1.jsonl)" -ge 201 ]; do sleep 3; done
  log "V75x part 1 paused after its first batch (V76 checks and brute-force samples go first)"
  for p in $1 $2; do ps -o args= -p $p | grep -qE "q73.py ../v75/solve.jsonl ../v75/ans.p1|EngineCore" && kill $p; sleep 4; done
  free 1
  CUDA_VISIBLE_DEVICES=1 $VP q47.py $D/q7_redo.jsonl $D/q7_redo_out.jsonl --long > $D/q7.log 2>&1
  if [ "$(wc -l < $D/q7_redo_out.jsonl)" = "$(wc -l < $D/q7_redo.jsonl)" ]; then
    cat $D/q7_redo_out.jsonl >> $D/q7_out.jsonl
    HW4_CLARIFY=74 HW4_SLOW=1 $PY vote47.py final --dir $D --rules73 --csv ../submission-v76.csv > $D/final.log 2>&1 \
      && log "V76 done: $(grep -h 'dev 31\|replaced' $D/vote.log $D/final.log | tr '\n' ' ')" || log "V76 FAILED: final"
  else log "V76 FAILED: step 7 incomplete"; fi
  free 1
  q73 1 $P/bf_in.jsonl $P/bf_q3.jsonl --ids $P/ids_search.txt --model qwen3 --mode think --n 4 --ctx 9216 --chunk 63 --until 05:45 > $P/bf_q3.log 2>&1 \
    && log "V77 brute force (Qwen3-8B, search tasks) done: $(wc -l < $P/bf_q3.jsonl) tasks" || log "V77 brute force (Qwen3-8B) FAILED"
  free 1
  q73 1 $R/solve.jsonl $R/ans.p1.jsonl --ids $R/ids1.txt --model qwen3 --mode think --n 1 --ctx 9216 --chunk 201 --until 05:20 > $R/ans.p1b.log 2>&1 \
    && log "V75x part 1 finished: $(wc -l < $R/ans.p1.jsonl) answers" || log "V75x part 1 (resumed) FAILED"
  free 1
  q73 1 $P/bf_in.jsonl $P/bf_q3v.jsonl --ids $P/ids_rest.txt --model qwen3 --mode think --n 4 --ctx 9216 --chunk 40 --until 05:50 > $P/bf_q3v.log 2>&1 \
    && log "V77 brute force (Qwen3-8B, other validation tasks) done: $(wc -l < $P/bf_q3v.jsonl) tasks" || log "V77 brute force (validation) FAILED"
}
gpu0() {
  until grep -qE '^[0-9]{2}-[0-9]{2} [0-9:]{5} V75x part 0 (done|FAILED)' ../status.log; do sleep 5; done
  free 0
  q73 0 $P/bf_in.jsonl $P/bf_q35.jsonl --ids $P/ids_search.txt --model qwen3.5 --mode think --n 2 --ctx 9216 --chunk 42 --until 05:45 > $P/bf_q35.log 2>&1 \
    && log "V77 brute force (Qwen3.5-9B, search tasks) done: $(wc -l < $P/bf_q35.jsonl) tasks" || log "V77 brute force (Qwen3.5-9B) FAILED"
}
log "V77 queue start (V76 step 7, then brute-force samples)"
gpu1 $1 $2 & gpu0 & wait
log "V77 queue done"
