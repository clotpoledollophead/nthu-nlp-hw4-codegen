#!/bin/bash
# The stages of today's line-up (12-27). Each waits for its inputs, scores them on the CPU and puts the next jobs into the GPU queue. Usage: stage.sh A|B|C|D. Written with Claude.
cd "$(dirname "$0")/.." || exit 1; O=$PWD; export OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= DROP="143 159 452 857 838"; PY="$O/../.venv5/bin/python -W ignore"; Q=$O/e214/q; LOG=$O/e214/run214.log
say() { echo "$(date '+%m-%d %H:%M') $*" | tee -a status.log; }; lines() { [ -f "$1" ] && wc -l < "$1" || echo 0; }; full() { [ -s "$1" ] && [ -s "$2" ] && [ "$(lines "$2")" -ge "$(lines "$1")" ]; }
put() { cp e455/jobs/$1 $Q/.$1.new && chmod +x $Q/.$1.new && mv $Q/.$1.new $Q/$1 && say "queued: $1"; }
over() { grep -q "$1 exit" $LOG; }; late() { [ "$(date +%m%d%H%M)" -ge "$1" ]; }
case $1 in
A) until full e452/in452.jsonl e452/out452_q3.jsonl && full e452/in452.jsonl e452/out452_q35.jsonl && { [ "$(ls e451/shares_*.json 2>/dev/null | wc -l)" -ge 7 ] || late 12271215; }; do late 12271600 && { say "stage A: gave up"; exit 1; }; sleep 10; done
   sleep 45; $PY e452/parse452.py > e452/score452.txt 2>&1; say "e452: parsed exit $?"; python3 e455/merge455.py > e455/merge455.txt 2>&1; tail -3 e452/score452.txt; cat e455/merge455.txt; grep -q "second round: yes" e455/merge455.txt && put c1_e455_round2.sh;;
B) until full e453/in_judge_q3.jsonl e453/out_judge_q3.jsonl && full e453/in_judge_q35.jsonl e453/out_judge_q35.jsonl; do late 12271700 && { say "stage B: gave up"; exit 1; }; sleep 10; done
   $PY e453/eval453.py > e453/score453.txt 2>&1; say "e453: scored exit $?"; cat e453/score453.txt; $PY e456/make456.py q3 && $PY e456/make456.py q35 && put c2_e456_q35.sh && put c3_e456_q3.sh;;
C) until over c1_e455_round2.sh; do late 12271730 && { say "stage C: gave up"; exit 1; }; sleep 10; done
   $PY e455/eval455.py > e455/score455.txt 2>&1; say "e455: scored exit $?"; cat e455/score455.txt; cd v89nb; export SRC=../e455/src455.py TAG=_d455 NEW_RIVALS=$O/e455/new455.json; p=(); for m in test orig short2; do $PY ../e455/dump455.py $m > ../e455/dump_$m.log 2>&1 & p+=($!); done; bad=0; for x in ${p[@]}; do wait $x || bad=1; done; cd ..; tail -qn 1 e455/dump_*.log; [ $bad = 0 ] && python3 e453/make453.py speak | head -1 && put d1_e455_both_sides.sh;;
D) until over c2_e456_q35.sh && over c3_e456_q3.sh; do late 12271800 && { say "stage D: gave up"; exit 1; }; sleep 10; done
   $PY e456/eval456.py > e456/score456.txt 2>&1; say "e456: scored exit $?"; cat e456/score456.txt;;
E) until over d1_e455_both_sides.sh; do late 12271830 && { say "stage E: gave up"; exit 1; }; sleep 10; done
   $PY e453/eval453.py > e453/score453_all.txt 2>&1; $PY e456/eval456.py > e456/score456_all.txt 2>&1; say "e453/e456 with the new results: scored exit $?"; cat e456/score456_all.txt;;
F) until full e457/in457.jsonl e457/out457_q3.jsonl && full e457/in457.jsonl e457/out457_q35.jsonl; do late 12271700 && { say "stage F: gave up"; exit 1; }; sleep 10; done
   $PY e457/parse457.py > e457/score457.txt 2>&1; say "e457: parsed exit $?"; tail -4 e457/score457.txt; grep -q "^-> go on" e457/score457.txt && put d2_e457_round2.sh;;
G) until over d2_e457_round2.sh; do late 12271830 && { say "stage G: gave up"; exit 1; }; sleep 10; done
   TAG=_r457 $PY night/changed.py > e457/score457b.txt 2>&1; say "e457: scored exit $?"; grep -v "loses a right" e457/score457b.txt;;
esac
