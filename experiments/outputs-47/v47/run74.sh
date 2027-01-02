#!/bin/bash
# V74 = V73 + new wording for 838 and 907 (clarify70 level 74). Everything on one GPU, one step after the other.
# Usage: bash run74.sh GPU
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v47
PY=../../.venv5/bin/python; VP=../../.venv-vllm/bin/python; N=../v74/new; D=../v74; mkdir -p $N; G=$1
export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 HW4_CLARIFY=74 BASE=../v72 BASELEVEL=72 NEWDIR=$N
log() { echo "$(date '+%m-%d %H:%M') $*" >> ../status.log; }
die() { log "V74 FAILED: $1"; exit 1; }
log "V74 start"
$PY build70.py ids > $D/build.log 2>&1 || die ids
for s in 2026 2027; do CUDA_VISIBLE_DEVICES=$G $PY gen47.py step2 $N/s2_${s}_new.jsonl --seed $s --ids $N/ids.txt > $N/s2_$s.log 2>&1 || die "7B $s"; done
$PY build70.py prep4 >> $D/build.log 2>&1 || die prep4
CUDA_VISIBLE_DEVICES=$G $VP q47.py $N/q4_in.jsonl $N/q4_out.jsonl > $N/q4.log 2>&1 || die q4
$PY build70.py prep5 >> $D/build.log 2>&1 || die prep5
CUDA_VISIBLE_DEVICES=$G $VP q47.py $N/q5_in.jsonl $N/q5_out.jsonl --long > $N/q5.log 2>&1 || die q5
CUDA_VISIBLE_DEVICES=$G $VP q47.py $N/q4_in.jsonl $N/q35_out.jsonl --model qwen3.5 > $N/q35.log 2>&1 || die q35
$PY build70.py merge 74 >> $D/build.log 2>&1 || die merge
$PY vote47.py vote --dir $D --rules73 --no-s1 --num35 $D/q35.jsonl > $D/vote.log 2>&1 || die vote
$PY build70.py redo7 74 >> $D/build.log 2>&1 || die redo7
CUDA_VISIBLE_DEVICES=$G $VP q47.py $D/q7_redo.jsonl $D/q7_redo_out.jsonl --long > $D/q7.log 2>&1 || die q7
[ "$(wc -l < $D/q7_redo_out.jsonl)" = "$(wc -l < $D/q7_redo.jsonl)" ] || die "step 7 incomplete"
cat $D/q7_redo_out.jsonl >> $D/q7_out.jsonl
$PY vote47.py final --dir $D --rules73 --csv ../submission-v74.csv > $D/final.log 2>&1 || die final
log "V74 done: $(grep -h 'dev 31\|replaced' $D/vote.log $D/final.log | tr '\n' ' ')"
