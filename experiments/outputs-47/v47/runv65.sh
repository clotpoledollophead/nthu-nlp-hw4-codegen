#!/bin/bash
# V65 = V61 with Qwen3.5-9B (revision c202236, vLLM FP8, thinking, text only) in place of Qwen3-8B in every Qwen3 role:
# step 4 (n=4 on the same 464 routed tasks), step 5 self-repair, step 7 checks. Steps 1-3 (1.5B LoRA, 7B, routing) and
# the vote (rules61) unchanged; still 3 models. Then the P65 pilot (runp65.sh).
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v47
PY=../../.venv5/bin/python; VP=../../.venv-vllm/bin/python; V=../v65
log() { echo "$(date '+%m-%d %H:%M') $*" >> ../status.log; }
until [ "$(grep -cE '^[0-9]{2}-[0-9]{2} [0-9:]{5} E-val done' ../status.log)" -ge 2 ]; do sleep 60; done
log "V65 start (Qwen3.5-9B in steps 4, 5, 7)"
for f in s1 s2_2026 s2_2027; do cp ../v61/$f.jsonl $V/; done; cp q4_in.jsonl routed.txt $V/
run() {  # $1 in, $2 out-tag, extra q47 args; retry without prefix caching if a part is incomplete
  local n=$(wc -l < $1)
  for np in "" "--no-prefix"; do
    CUDA_VISIBLE_DEVICES=0 $VP q47.py $1 $V/$2.p0.jsonl --part 0/2 --model qwen3.5 $np "${@:3}" >> $V/$2.p0.log 2>&1 &
    CUDA_VISIBLE_DEVICES=1 $VP q47.py $1 $V/$2.p1.jsonl --part 1/2 --model qwen3.5 $np "${@:3}" >> $V/$2.p1.log 2>&1 &
    wait
    local got=$(cat $V/$2.p0.jsonl $V/$2.p1.jsonl 2>/dev/null | wc -l)
    [ "$got" -ge "$n" ] && break
    log "V65: $2 has $got/$n after run '${np:-prefix}', retrying"
  done
  cat $V/$2.p0.jsonl $V/$2.p1.jsonl > $V/$2.jsonl
}
run $V/q4_in.jsonl q4_out
$PY vote47.py prep5 --dir $V > $V/prep5.log 2>&1
run $V/q5_in.jsonl q5_out --long
$PY vote47.py vote --dir $V --rules61 --dump $V/pool.json > $V/vote.log 2>&1
run $V/q7_in.jsonl q7_out --long
$PY vote47.py final --dir $V --rules61 --csv ../submission-v65.csv > $V/final.log 2>&1
log "V65 done: $(grep -h 'changed\|replaced\|dev 31' $V/vote.log $V/final.log | tr '\n' ' ') | vs V61: $(python3 -c "
import csv
a={r['task_id']:r['outputs'] for r in csv.DictReader(open('../submission-v61.csv'))}
b={r['task_id']:r['outputs'] for r in csv.DictReader(open('../submission-v65.csv'))}
print(sum(a[t]!=b[t] for t in a), 'test tasks differ')" 2>&1)"
./runp65.sh
