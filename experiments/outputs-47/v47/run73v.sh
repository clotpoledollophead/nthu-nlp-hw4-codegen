#!/bin/bash
# V73 = V72 + --rules73 (either_or_words, first_n_items). CPU part right after V72; the few step-7 checks run on GPU 1 when
# run73b.sh reaches them (it waits for ../v73v/q7_redo.jsonl), then the final CSV.
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v47
PY=../../.venv5/bin/python; D=../v73v; mkdir -p $D; export HW4_CLARIFY=72
log() { echo "$(date '+%m-%d %H:%M') $*" >> ../status.log; }
die() { log "V73 FAILED: $1"; exit 1; }
until grep -qE '^[0-9]{2}-[0-9]{2} [0-9:]{5} V72 done' ../status.log; do grep -qE '^[0-9]{2}-[0-9]{2} [0-9:]{5} V72 FAILED' ../status.log && die "V72 failed"; sleep 5; done
$PY build73.py copy $D > $D/build.log 2>&1 || die copy
$PY vote47.py vote --dir $D --rules73 --no-s1 --num35 $D/q35.jsonl > $D/vote.log 2>&1 || die vote
$PY build73.py redo7 $D >> $D/build.log 2>&1 || die redo7
$PY vote47.py final --dir $D --rules73 --csv ../submission-v73-nocheck.csv > $D/final0.log 2>&1 || die final0
log "V73 voted (step-7 checks waiting for GPU 1): $(grep -h 'V73 changes' $D/build.log | cut -c1-300 | tr '\n' ' ')"
touch $D/ready
until [ -s $D/checked ]; do sleep 5; done
cat $D/q7_redo_out.jsonl >> $D/q7_out.jsonl
$PY vote47.py final --dir $D --rules73 --csv ../submission-v73.csv > $D/final.log 2>&1 || die final
log "V73 done: $(grep -h 'replaced\|dev 31' $D/final.log | tr '\n' ' ')"
