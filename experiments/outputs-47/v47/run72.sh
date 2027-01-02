#!/bin/bash
# V72 = V71 with clearer wording for 838 and 907 (clarify70 level 72). Starts when V71 is done; same steps as run70.sh.
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v47
PY=../../.venv5/bin/python; VP=../../.venv-vllm/bin/python; N=../v72/new; D=../v72; mkdir -p $N
log() { echo "$(date '+%m-%d %H:%M') $*" >> ../status.log; }
die() { log "V72 FAILED: $1"; exit 1; }
until grep -qE '^[0-9]{2}-[0-9]{2} [0-9:]{5} V71 done' ../status.log; do grep -qE '^[0-9]{2}-[0-9]{2} [0-9:]{5} V70/V71 FAILED' ../status.log && die "V71 failed"; sleep 5; done
export HW4_CLARIFY=72 BASE=../v71 BASELEVEL=71 NEWDIR=$N; log "V72 start"
$PY build70.py ids > $D/build.log 2>&1 || die ids
CUDA_VISIBLE_DEVICES=0 $PY gen47.py step2 $N/s2_2026_new.jsonl --seed 2026 --ids $N/ids.txt > $N/s2a.log 2>&1 &
CUDA_VISIBLE_DEVICES=1 $PY gen47.py step2 $N/s2_2027_new.jsonl --seed 2027 --ids $N/ids.txt > $N/s2b.log 2>&1 &
wait
$PY build70.py prep4 >> $D/build.log 2>&1 || die prep4
CUDA_VISIBLE_DEVICES=1 $VP q47.py $N/q4_in.jsonl $N/q35_out.jsonl --model qwen3.5 > $N/q35.log 2>&1 &
Q35=$!
CUDA_VISIBLE_DEVICES=0 $VP q47.py $N/q4_in.jsonl $N/q4_out.jsonl > $N/q4.log 2>&1
$PY build70.py prep5 >> $D/build.log 2>&1 || die prep5
CUDA_VISIBLE_DEVICES=0 $VP q47.py $N/q5_in.jsonl $N/q5_out.jsonl --long > $N/q5.log 2>&1
wait $Q35
$PY build70.py merge 72 >> $D/build.log 2>&1 || die merge
$PY vote47.py vote --dir $D --rules70 --no-s1 --num35 $D/q35.jsonl > $D/vote.log 2>&1 || die vote
$PY build70.py redo7 72 >> $D/build.log 2>&1 || die redo7
CUDA_VISIBLE_DEVICES=0 $VP q47.py $D/q7_redo.jsonl $D/q7_redo_out.jsonl --long > $D/q7.log 2>&1
[ "$(wc -l < $D/q7_redo_out.jsonl)" = "$(wc -l < $D/q7_redo.jsonl)" ] || die "step 7 incomplete"
cat $D/q7_redo_out.jsonl >> $D/q7_out.jsonl
$PY vote47.py final --dir $D --rules70 --csv ../submission-v72.csv > $D/final.log 2>&1 || die final
log "V72 done: $(grep -h 'dev 31\|replaced' $D/vote.log $D/final.log | tr '\n' ' ')"
