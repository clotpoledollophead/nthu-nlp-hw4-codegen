#!/bin/bash
# V70 and V71 (see build70.py): one generation run for the reworded prompts, then a vote, step-7 checks and a CSV for each version.
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v47
PY=../../.venv5/bin/python; VP=../../.venv-vllm/bin/python; N=../v71/new; mkdir -p $N ../v70
log() { echo "$(date '+%m-%d %H:%M') $*" >> ../status.log; }
die() { log "V70/V71 FAILED: $1"; exit 1; }
export HW4_CLARIFY=71; log "V70/V71 start"
$PY build70.py ids > ../v71/build.log 2>&1 || die ids
CUDA_VISIBLE_DEVICES=0 $PY gen47.py step2 $N/s2_2026_new.jsonl --seed 2026 --ids $N/ids.txt > $N/s2a.log 2>&1 &
CUDA_VISIBLE_DEVICES=1 $PY gen47.py step2 $N/s2_2027_new.jsonl --seed 2027 --ids $N/ids.txt > $N/s2b.log 2>&1 &
wait
$PY build70.py prep4 >> ../v71/build.log 2>&1 || die prep4
CUDA_VISIBLE_DEVICES=1 $VP q47.py $N/q4_in.jsonl $N/q35_out.jsonl --model qwen3.5 > $N/q35.log 2>&1 &
Q35=$!
CUDA_VISIBLE_DEVICES=0 $VP q47.py $N/q4_in.jsonl $N/q4_out.jsonl > $N/q4.log 2>&1
$PY build70.py prep5 >> ../v71/build.log 2>&1 || die prep5
CUDA_VISIBLE_DEVICES=0 $VP q47.py $N/q5_in.jsonl $N/q5_out.jsonl --long > $N/q5.log 2>&1
wait $Q35
for v in 70 71; do  # one after the other: two votes at once could make slow programs time out in the sandbox
  D=../v$v; export HW4_CLARIFY=$v
  $PY build70.py merge $v >> $D/build.log 2>&1 || die "merge $v"
  $PY vote47.py vote --dir $D --rules70 --no-s1 --num35 $D/q35.jsonl > $D/vote.log 2>&1 || die "vote $v"
  $PY build70.py redo7 $v >> $D/build.log 2>&1 || die "redo7 $v"
done
CUDA_VISIBLE_DEVICES=0 $VP q47.py ../v70/q7_redo.jsonl ../v70/q7_redo_out.jsonl --long > ../v70/q7.log 2>&1 &
CUDA_VISIBLE_DEVICES=1 $VP q47.py ../v71/q7_redo.jsonl ../v71/q7_redo_out.jsonl --long > ../v71/q7.log 2>&1 &
wait
for v in 70 71; do
  D=../v$v; export HW4_CLARIFY=$v
  [ "$(wc -l < $D/q7_redo_out.jsonl)" = "$(wc -l < $D/q7_redo.jsonl)" ] || die "step 7 incomplete $v"
  cat $D/q7_redo_out.jsonl >> $D/q7_out.jsonl
  $PY vote47.py final --dir $D --rules70 --csv ../submission-v$v.csv > $D/final.log 2>&1 || die "final $v"
  log "V$v done: $(grep -h 'dev 31\|replaced' $D/vote.log $D/final.log | tr '\n' ' ')"
done
