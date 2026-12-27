#!/bin/bash
# Night of 12-26/27: as soon as an answer file is complete, its programs are run on the CPU and the test is scored by the rules in EXPERIMENTS.md; the second rounds of E442 and E448 are put into the GPU queue. It ends at 07:00 (stop.sh stops the queue). Results: night/*.txt. Written with Claude.
cd "$(dirname "$0")/.." || exit 1; O=$PWD; N=$O/night; export OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= DROP="143 159 452 857 838"; PY="../.venv5/bin/python -W ignore"
say() { echo "$(date '+%m-%d %H:%M') night: $*" | tee -a $N/loop.log >> status.log; }
full() { [ -s "$1" ] && [ "$(wc -l < "$1")" -ge "$2" ]; }
ended() { grep -q "gpuq: $1 exit" e214/run214.log; }                              # the job has ended
once() { [ -e $N/done_$1 ] && return 1; touch $N/done_$1; }                        # every step runs once
share() { full "$2" $3 && once "$4_$5" || return; local d=$4; $PY e444/shares440.py $1 $2 $d/shares_$5.json $d/programs_$5.json > $d/shares_$5.log 2>&1; say "shares $d/$5 exit $?"; }
score() { local out=$1; shift; echo "### $(date '+%m-%d %H:%M') $*" >> $N/$out.txt; "$@" >> $N/$out.txt 2>&1; say "scored $out ($(basename "${@: -1}")) exit $?"; }
while :; do
  share def e430/raw_names.jsonl 577 e430 names; share def e430/raw_near24.jsonl 577 e430 near24; share def e430/raw_header35.jsonl 577 e430 header35; share def e430/raw_header3.jsonl 577 e430 header3
  share def e444/raw_rand35.jsonl 2885 e444 rand35; share page e444/raw_page35.jsonl 577 e444 page35; share def e444/raw_names35.jsonl 577 e444 names35; share def e444/raw_rand3.jsonl 2885 e444 rand3; share page e444/raw_page3.jsonl 577 e444 page3; share def e444/raw_names3.jsonl 577 e444 names3
  share def e442/raw_header.jsonl 472 e442 header; share page e442/raw_page.jsonl 472 e442 page; share def e442/raw_middle.jsonl 472 e442 middle; share def e442/raw_header35.jsonl 472 e442 header35; share def e442/raw_header3.jsonl 472 e442 header3; share def e442/raw_names.jsonl 344 e442 names
  full e432/out432.jsonl 14524 && once e432 && { score e432 $PY e432/eval432.py; score e432 $PY e369/choose369.py _bL _bL _bL ER; }
  full e441/out_q35.jsonl 7262 && full e441/out_q3.jsonl 7262 && full e432/out432.jsonl 14524 && once e441 && { score e441 $PY night/eval441.py; score e441 $PY e369/choose369.py _bL3 _bL3 _bL3 ER; }
  [ -s e430/shares_names.json ] && [ -s e430/shares_near24.json ] && once e430a && { score e430 $PY e430/eval430.py; score e430 $PY e369/choose369.py _bPall _bPall _bPall; }
  [ -s e430/shares_names.json ] && [ -s e430/shares_near24.json ] && [ -s e430/shares_header35.json ] && [ -s e430/shares_header3.json ] && once e430b && { score e430 $PY e430/eval430.py; score e430 $PY e369/choose369.py _bPmore _bPmore _bPmore; }
  full e431/out_q35.jsonl 107 && full e431/out_q3.jsonl 107 && once e431 && { score e431 $PY e424/shares424.py chat e431/out_q35.jsonl e431/shares_q35.json; score e431 $PY e424/shares424.py chat e431/out_q3.jsonl e431/shares_q3.json; score e431 $PY batch/evalbatch.py E431=shares:e431/shares_q35.json,e431/shares_q3.json; score e431 $PY e369/choose369.py _bE431 _bE431 _bE431 ER; }
  ended a2z_e446_second_judge.sh && once e446 && score e446 $PY night/eval_exact.py J8
  ended a4z_e440_rest.sh && once e440 && score e440 env TAG=_h40 $PY night/changed.py
  if [ -s e442/shares_header.json ] && [ -s e442/shares_page.json ] && [ -s e442/shares_middle.json ] && [ -s e442/shares_header35.json ] && [ -s e442/shares_header3.json ] && once e442; then
    score e442 $PY e442/prep442.py
    if grep -q "go on with the comparisons" $N/e442.txt; then printf '#!/bin/bash\n# E442, second round: comparisons, reverse test and slower look for the new results of the exact descriptions. Written with Claude.\nexport NEW_RIVALS=%s\n../v89nb/other89.sh _f442 ../e442/src442.py "test style" "choose choose_steps with_rules without_rules by_steps every_step_think reverse think last_line"\n' $O/e442/new442.json > e214/q/c9_e442_rivals.sh; say "queued c9_e442_rivals.sh"; fi
  fi
  ended c9_e442_rivals.sh && once e442b && { score e442 env TAG=_f442 $PY night/changed.py; score e442 env TAG=_f442 PX=1 $PY night/changed.py; }
  if [ -s e444/shares_rand35.json ] && [ -s e444/shares_page35.json ] && [ -s e444/shares_names35.json ] && [ -s e444/shares_rand3.json ] && [ -s e444/shares_page3.json ] && [ -s e444/shares_names3.json ] && [ -s e430/shares_header35.json ] && [ -s e430/shares_header3.json ] && [ -s e430/shares_near24.json ] && [ -s e430/shares_names.json ] && once e448; then
    score e448 $PY e448/prep448.py; score e445 $PY night/eval445.py
    [ -s e448/new448.json ] && { printf '#!/bin/bash\n# E448: comparisons and slower looks for the short descriptions with the memory evidence M and the new results of the two other models. Written with Claude.\nexport NEW_RIVALS=%s\n../v89nb/other89.sh _m448 ../e448/src448.py "test orig short2" "choose with_rules without_rules think last_line"\n' $O/e448/new448.json > e214/q/e1_e448_round2.sh; say "queued e1_e448_round2.sh"; }
  fi
  ended e1_e448_round2.sh && once e445b && score e445 $PY night/eval445.py
  ended e91_e447_like_q35.sh && ended e92_e447_like_q3.sh && ended e93_e447_like_7b.sh && once e447 && score e447 $PY night/eval_exact.py LX
  [ "$(date +%m%d%H%M)" -ge 12270700 ] && { say "07:00: scoring loop ended"; exit 0; }
  sleep 15
done
