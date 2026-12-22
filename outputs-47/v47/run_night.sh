#!/bin/bash
# Overnight GPU queue after run49s.sh (user: until 08:30 12-22). Each phase starts only if it can end before 08:30.
#  V54  second Qwen3 sampling of steps 4-5 (seed 2027) added to V48 -> 8 Qwen3 candidates per routed task (w 10; V54h w 5)
#  V55  close votes: 4 step-7 checks of each of the two top programs; switch to B if B is kept more often (>= 3 of 4)
#  V53b 4 more step-7 checks of V48 (seed 2028) for the check-count study
#  V56  third sampling (seed 2028) -> 12 Qwen3 candidates
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v47
PY=../../.venv5/bin/python; VP=../../.venv-vllm/bin/python
log() { echo "$(date '+%m-%d %H:%M') $*" >> ../status.log; }
q() { CUDA_VISIBLE_DEVICES=$1 $VP q47.py "${@:2}"; }
two() { q 0 "$1" "$2.p1.jsonl" --part 1/2 "${@:3}" > "$2.p1.log" 2>&1 & q 1 "$1" "$2.p0.jsonl" --part 0/2 "${@:3}" > "$2.p0.log" 2>&1 & wait; cat "$2.p0.jsonl" "$2.p1.jsonl" > "$2.jsonl"; }
fits() { [ $(( $(date -d "tomorrow 08:30" +%s) - $(date +%s) )) -ge $(( $1 * 60 )) ] || [ $(( $(date -d "today 08:30" +%s) - $(date +%s) )) -ge $(( $1 * 60 )) ]; }
deadline=$(date -d "$( [ $(date +%H) -lt 9 ] && echo today || echo tomorrow ) 08:30" +%s)
fits() { [ $(( deadline - $(date +%s) )) -ge $(( $1 * 60 )) ]; }
finish() {  # $1 dir, $2 csv, extra vote flags...
  local d=$1 csv=$2; shift 2
  for f in s1 s2_2026 s2_2027; do cp ../v48/$f.jsonl $d/; done
  $PY vote47.py vote --dir $d "$@" > $d/vote.log 2>&1
  $PY extra48.py redo7 ../v48 $d > $d/redo7.log 2>&1
  [ -s $d/q7_redo.jsonl ] && two $d/q7_redo.jsonl $d/q7_redo_out --long
  cat $d/q7_redo_out.jsonl >> $d/q7_out.jsonl 2>/dev/null
  $PY vote47.py final --dir $d --csv $csv > $d/final.log 2>&1
  log "$(basename $d) done: $(grep -h 'dev 31\|changed\|replaced' $d/vote.log $d/redo7.log $d/final.log | tr '\n' ' ')"
}
until grep -q "run49s chain done" ../status.log; do sleep 60; done
log "night queue start (until 08:30)"
# V54 (~2 h)
if fits 130; then
  mkdir -p ../v54b ../v54 ../v54h
  two q4_in.jsonl ../v54b/q4_out --seed 2027
  $PY vote47.py prep5 --dir ../v54b > ../v54b/prep5.log 2>&1
  two ../v54b/q5_in.jsonl ../v54b/q5_out --long --seed 2027
  $PY extra48.py addseed ../v48 ../v54b ../v54 > ../v54/merge.log 2>&1
  cp ../v54/q4_out.jsonl ../v54/q5_out.jsonl ../v54h/
  finish ../v54 ../submission-v54.csv
  finish ../v54h ../submission-v54h.csv --q3w 5
fi
# V55 (~30 min)
if fits 40; then
  mkdir -p ../v55
  $PY close48.py ../v48 ../v55/close.txt ../v55/close.jsonl > ../v55/prep.log 2>&1
  $PY extra48.py verify2 ../v55 >> ../v55/prep.log 2>&1
  two ../v55/v_in.jsonl ../v55/v_out --long
  $PY extra48.py verify2_final ../submission-v48.csv ../v55 > ../v55/final.log 2>&1
  cp ../v55/submission.csv ../submission-v55.csv
  log "V55 done: $(tail -n 1 ../v55/final.log)"
fi
# V53b (~1 h)
if fits 70; then
  two ../v48/q7_in.jsonl ../v53/q7c --long --seed 2028
  log "V53b extra checks done: $(wc -l < ../v53/q7c.jsonl)"
fi
# V56 (~2 h)
if fits 130; then
  mkdir -p ../v56b ../v56
  two q4_in.jsonl ../v56b/q4_out --seed 2028
  $PY vote47.py prep5 --dir ../v56b > ../v56b/prep5.log 2>&1
  two ../v56b/q5_in.jsonl ../v56b/q5_out --long --seed 2028
  $PY extra48.py addseed ../v54 ../v56b ../v56 > ../v56/merge.log 2>&1
  finish ../v56 ../submission-v56.csv
fi
log "night queue done"
