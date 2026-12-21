#!/bin/bash
# V48 (391 rule fix) finish, then V49 (12k thinking for cut step-4 samples) on GPU1 and V50 (V41 prediction bonus) on GPU0;
# V51 = V48 + step-7 sentinel guard (CPU). Every version: vote47 final -> ../submission-v4X.csv
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v47
PY=../../.venv5/bin/python; VP=../../.venv-vllm/bin/python
log() { echo "$(date '+%m-%d %H:%M') $*" >> ../status.log; }
q() { CUDA_VISIBLE_DEVICES=$1 $VP q47.py "${@:2}"; }
until [ -s ../v48/q7_redo.jsonl ] && ! pgrep -f "vote47.py vote --dir ../v48" >/dev/null; do sleep 30; done
# lane GPU0: V50 predictions (runs while GPU1 finishes V48 and runs V49)
lane0() {
  $PY extra48.py pred . ../v50 > ../v50/prep.log 2>&1
  q 0 ../v50/pred_in.jsonl ../v50/pred_out.jsonl > ../v50/pred.log 2>&1
  for f in s1 s2_2026 s2_2027 q4_out q5_out; do cp ../v48/$f.jsonl ../v50/; done
  until [ -f ../v48/final.log ]; do sleep 30; done
  $PY vote47.py vote --dir ../v50 --pred ../v50/pred_out.jsonl > ../v50/vote.log 2>&1
  $PY extra48.py redo7 ../v48 ../v50 > ../v50/redo7.log 2>&1
  [ -s ../v50/q7_redo.jsonl ] && q 0 ../v50/q7_redo.jsonl ../v50/q7_redo_out.jsonl --long > ../v50/q7.log 2>&1
  cat ../v50/q7_redo_out.jsonl >> ../v50/q7_out.jsonl 2>/dev/null
  $PY vote47.py final --dir ../v50 --csv ../submission-v50.csv > ../v50/final.log 2>&1
  log "V50 done: $(grep -h 'dev 31\|preds\|changed' ../v50/vote.log ../v50/redo7.log ../v50/final.log | tr '\n' ' ')"
}
lane1() {
  q 1 ../v48/q7_redo.jsonl ../v48/q7_redo_out.jsonl --long > ../v48/q7.log 2>&1
  cat ../v48/q7_redo_out.jsonl >> ../v48/q7_out.jsonl
  $PY vote47.py final --dir ../v48 --csv ../submission-v48.csv > ../v48/final.log 2>&1
  log "V48 done: $(grep -v Loaded ../v48/final.log | tr '\n' ' ')"
  mkdir -p ../v51; $PY vote47.py final --dir ../v48 --sentinel --csv ../submission-v51.csv > ../v51/final.log 2>&1
  log "V51 done: $(grep -v Loaded ../v51/final.log | tr '\n' ' ')"
  mkdir -p ../v49
  $PY extra48.py cut4 ../v48 ../v49 > ../v49/prep.log 2>&1
  q 1 ../v49/q4_cut_in.jsonl ../v49/q4_cut_out.jsonl --think 12288 > ../v49/q4.log 2>&1
  $PY extra48.py merge4 ../v48 ../v49 >> ../v49/prep.log 2>&1
  q 1 ../v49/q5_redo_in.jsonl ../v49/q5_redo_out.jsonl --long > ../v49/q5.log 2>&1
  $PY extra48.py merge5 ../v48 ../v49 >> ../v49/prep.log 2>&1
  for f in s1 s2_2026 s2_2027; do cp ../v48/$f.jsonl ../v49/; done
  $PY vote47.py vote --dir ../v49 > ../v49/vote.log 2>&1
  $PY extra48.py redo7 ../v48 ../v49 > ../v49/redo7.log 2>&1
  [ -s ../v49/q7_redo.jsonl ] && q 1 ../v49/q7_redo.jsonl ../v49/q7_redo_out.jsonl --long > ../v49/q7.log 2>&1
  cat ../v49/q7_redo_out.jsonl >> ../v49/q7_out.jsonl 2>/dev/null
  $PY vote47.py final --dir ../v49 --csv ../submission-v49.csv > ../v49/final.log 2>&1
  log "V49 done: $(grep -h 'cut samples\|dev 31\|changed' ../v49/prep.log ../v49/vote.log ../v49/redo7.log ../v49/final.log | tr '\n' ' ')"
}
mkdir -p ../v50
lane0 & lane1 & wait
log "V48-V51 chain done"
