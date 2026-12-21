#!/bin/bash
# V47 steps 3-7 after run_a.sh / run_b.sh: Qwen3-8B (vLLM FP8) on both GPUs, two halves per step
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v47
PY=../../.venv5/bin/python; VP=../../.venv-vllm/bin/python
log() { echo "$(date '+%m-%d %H:%M') V47 $*" >> ../status.log; echo "$(date '+%m-%d %H:%M') $*"; }
n() { [ -f "$1" ] && wc -l < "$1" || echo 0; }
until [ "$(n s1.jsonl)" -ge 631 ] && [ "$(n s2_2026.jsonl)" -ge 631 ]; do sleep 60; done
$PY vote47.py route > route.log 2>&1; log "$(tail -n 1 route.log)"
until grep -q "^EXIT" ../vllm_install.log; do sleep 60; done
grep -q "^EXIT 0" ../vllm_install.log || { log "vLLM install failed, stopping"; exit 1; }
two() {  # $1 in, $2 out stem, $3 extra flag; GPU1 now, GPU0 once 7B s2027 is done
  CUDA_VISIBLE_DEVICES=1 $VP q47.py $1 $2.p0.jsonl --part 0/2 $3 > $2.p0.log 2>&1 &
  until [ "$(n s2_2027.jsonl)" -ge 631 ] && ! pgrep -f "gen47.py step2 s2_2027" > /dev/null; do sleep 60; done
  CUDA_VISIBLE_DEVICES=0 $VP q47.py $1 $2.p1.jsonl --part 1/2 $3 > $2.p1.log 2>&1 &
  wait
  cat $2.p0.jsonl $2.p1.jsonl > $2.jsonl
  [ "$(n $2.jsonl)" -gt 0 ] || { log "$2 empty, stopping (see $2.p0.log)"; exit 1; }
}
two q4_in.jsonl q4_out ""; log "step 4 done: $(n q4_out.jsonl) tasks"
$PY vote47.py prep5 > prep5.log 2>&1
two q5_in.jsonl q5_out --long; log "step 5 done: $(n q5_out.jsonl) prompts"
$PY vote47.py vote > vote.log 2>&1; log "step 6: $(grep 'dev 31' vote.log)"
two q7_in.jsonl q7_out --long; log "step 7 checks done: $(n q7_out.jsonl)"
$PY vote47.py final --csv ../submission-v47.csv > final.log 2>&1; log "final: $(grep -v Loaded final.log | tr '\n' ' ')"
