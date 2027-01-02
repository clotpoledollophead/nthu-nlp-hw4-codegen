#!/bin/bash
# V49 split over both GPUs, V50 (resume), then V52 (second self-repair round) and V53 (4 more step-7 checks, seed 2027)
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v47
PY=../../.venv5/bin/python; VP=../../.venv-vllm/bin/python
log() { echo "$(date '+%m-%d %H:%M') $*" >> ../status.log; }
q() { CUDA_VISIBLE_DEVICES=$1 $VP q47.py "${@:2}"; }
# phase 1: V50 predictions (GPU0) | V49 cut samples half 0 (GPU1)
( q 0 ../v50/pred_in.jsonl ../v50/pred_out.jsonl >> ../v50/pred.log 2>&1
  q 0 ../v49/q4_cut_in.jsonl ../v49/q4_cut_out.p1.jsonl --part 1/2 --think 12288 > ../v49/q4.p1.log 2>&1 ) &
q 1 ../v49/q4_cut_in.jsonl ../v49/q4_cut_out.p0.jsonl --part 0/2 --think 12288 > ../v49/q4.p0.log 2>&1 &
wait
log "V50 predictions + V49 12k step-4 samples done"
cat ../v49/q4_cut_out.p0.jsonl ../v49/q4_cut_out.p1.jsonl > ../v49/q4_cut_out.jsonl
# CPU: V50 vote, V49 merge, V52 prep
for f in s1 s2_2026 s2_2027 q4_out q5_out; do cp ../v48/$f.jsonl ../v50/; done
$PY vote47.py vote --dir ../v50 --pred ../v50/pred_out.jsonl > ../v50/vote.log 2>&1 && $PY extra48.py redo7 ../v48 ../v50 > ../v50/redo7.log 2>&1 &
$PY extra48.py merge4 ../v48 ../v49 >> ../v49/prep.log 2>&1
mkdir -p ../v52; $PY extra48.py round2 ../v48 ../v52 > ../v52/prep.log 2>&1
wait
# phase 2: V49 step-5 redo (two halves)
q 0 ../v49/q5_redo_in.jsonl ../v49/q5_redo_out.p1.jsonl --part 1/2 --long > ../v49/q5.p1.log 2>&1 &
q 1 ../v49/q5_redo_in.jsonl ../v49/q5_redo_out.p0.jsonl --part 0/2 --long > ../v49/q5.p0.log 2>&1 &
wait
cat ../v49/q5_redo_out.p0.jsonl ../v49/q5_redo_out.p1.jsonl > ../v49/q5_redo_out.jsonl
$PY extra48.py merge5 ../v48 ../v49 >> ../v49/prep.log 2>&1
for f in s1 s2_2026 s2_2027; do cp ../v48/$f.jsonl ../v49/; cp ../v48/$f.jsonl ../v52/; done
$PY vote47.py vote --dir ../v49 > ../v49/vote.log 2>&1 && $PY extra48.py redo7 ../v48 ../v49 > ../v49/redo7.log 2>&1
# phase 3: step-7 redo for V50 + V49 (GPU0) | V52 round-2 repair half 0 (GPU1)
( [ -s ../v50/q7_redo.jsonl ] && q 0 ../v50/q7_redo.jsonl ../v50/q7_redo_out.jsonl --long > ../v50/q7.log 2>&1
  cat ../v50/q7_redo_out.jsonl >> ../v50/q7_out.jsonl 2>/dev/null
  $PY vote47.py final --dir ../v50 --csv ../submission-v50.csv > ../v50/final.log 2>&1
  log "V50 done: $(grep -h 'dev 31\|changed\|replaced' ../v50/vote.log ../v50/redo7.log ../v50/final.log | tr '\n' ' ')"
  [ -s ../v49/q7_redo.jsonl ] && q 0 ../v49/q7_redo.jsonl ../v49/q7_redo_out.jsonl --long > ../v49/q7.log 2>&1
  cat ../v49/q7_redo_out.jsonl >> ../v49/q7_out.jsonl 2>/dev/null
  $PY vote47.py final --dir ../v49 --csv ../submission-v49.csv > ../v49/final.log 2>&1
  log "V49 done: $(grep -h 'cut samples\|dev 31\|changed\|replaced' ../v49/prep.log ../v49/vote.log ../v49/redo7.log ../v49/final.log | tr '\n' ' ')"
  q 0 ../v52/q5_in.jsonl ../v52/q5_out.p1.jsonl --part 1/2 --long > ../v52/q5.p1.log 2>&1 ) &
q 1 ../v52/q5_in.jsonl ../v52/q5_out.p0.jsonl --part 0/2 --long > ../v52/q5.p0.log 2>&1 &
wait
cat ../v52/q5_out.p0.jsonl ../v52/q5_out.p1.jsonl > ../v52/q5_out.jsonl
$PY vote47.py vote --dir ../v52 > ../v52/vote.log 2>&1 && $PY extra48.py redo7 ../v48 ../v52 > ../v52/redo7.log 2>&1
# phase 4: V52 step-7 redo (GPU0) | V53 extra checks seed 2027 (both GPUs, V48's step-7 prompts)
mkdir -p ../v53
( [ -s ../v52/q7_redo.jsonl ] && q 0 ../v52/q7_redo.jsonl ../v52/q7_redo_out.jsonl --long > ../v52/q7.log 2>&1
  cat ../v52/q7_redo_out.jsonl >> ../v52/q7_out.jsonl 2>/dev/null
  $PY vote47.py final --dir ../v52 --csv ../submission-v52.csv > ../v52/final.log 2>&1
  log "V52 done: $(grep -h 'round-2\|dev 31\|changed\|replaced' ../v52/prep.log ../v52/vote.log ../v52/redo7.log ../v52/final.log | tr '\n' ' ')"
  q 0 ../v48/q7_in.jsonl ../v53/q7b.p1.jsonl --part 1/2 --long --seed 2027 > ../v53/q7b.p1.log 2>&1 ) &
q 1 ../v48/q7_in.jsonl ../v53/q7b.p0.jsonl --part 0/2 --long --seed 2027 > ../v53/q7b.p0.log 2>&1 &
wait
cat ../v53/q7b.p0.jsonl ../v53/q7b.p1.jsonl > ../v53/q7b_out.jsonl
log "V53 extra step-7 checks done: $(wc -l < ../v53/q7b_out.jsonl); run49s chain done"
