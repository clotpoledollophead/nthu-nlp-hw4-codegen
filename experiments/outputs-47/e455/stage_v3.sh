#!/bin/bash
# New plan of 12-27 10:20 (E452's answers take 8 per minute, not 25). Same scoring as stage_v2.sh; only the order and the split of the second round change. Usage: stage_v3.sh W|C|E|A|H. Written with Claude.
cd "$(dirname "$0")/.." || exit 1; O=$PWD; export OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= DROP="143 159 452 857 838"; PY="$O/../.venv5/bin/python -W ignore"; Q=$O/e214/q; LOG=$O/e214/run214.log
say() { echo "$(date '+%m-%d %H:%M') $*" | tee -a status.log; }; lines() { [ -f "$1" ] && wc -l < "$1" || echo 0; }; full() { [ -s "$1" ] && [ -s "$2" ] && [ "$(lines "$2")" -ge "$(lines "$1")" ]; }
put() { cp e455/jobs/$1 $Q/.$1.new && chmod +x $Q/.$1.new && mv $Q/.$1.new $Q/$1 && say "queued: $1"; }
over() { grep -q "$1 exit" $LOG; }; late() { [ "$(date +%m%d%H%M)" -ge "$1" ]; }
case $1 in
W) # stops Qwen3-8B's part of E452 after its first block (256 prompts: all labelled tasks and 152 practice tasks) and puts the rest at the end of the queue
   until [ "$(lines e452/out452_q3.jsonl)" -ge 256 ]; do over b2_e452_q3.sh && exit 0; late 12271145 && break; sleep 4; done
   p=$(pgrep -f "worker452.py ../e452/in452.jsonl ../e452/out452_q3.jsonl" | head -1); [ -n "$p" ] && kill $p && say "e452: Qwen3-8B stopped after $(lines e452/out452_q3.jsonl) prompts, the rest comes later"; put c7_e452_q3_rest.sh;;
C) until over c1_e455a_round2.sh; do late 12271830 && { say "stage C: gave up"; exit 1; }; sleep 10; done
   $PY e455/eval455.py _m448 _r455a > e455/score455a.txt 2>&1; say "e455a: scored exit $?"; cat e455/score455a.txt; cd v89nb; export SRC=../e455/src455.py TAG=_d455a NEW_RIVALS=$O/e455/new455a.json; p=(); for m in test orig short2; do $PY ../e455/dump455.py $m > ../e455/dump_$m.log 2>&1 & p+=($!); done; bad=0; for x in ${p[@]}; do wait $x || bad=1; done; cd ..; tail -qn 1 e455/dump_*.log; [ $bad = 0 ] && python3 e453/make453.py speak | head -1 && put d1_e455_both_sides.sh;;
E) until over d1_e455_both_sides.sh; do late 12272000 && { say "stage E: gave up"; exit 1; }; sleep 10; done
   $PY e453/eval453.py > e453/score453_all.txt 2>&1; $PY e456/eval456.py > e456/score456_all.txt 2>&1; say "e453/e456 with the new results: scored exit $?"; cat e456/score456_all.txt;;
A) until full e452/in452.jsonl e452/out452_q3.jsonl && full e452/in452.jsonl e452/out452_q35.jsonl; do late 12271930 && { say "stage A: gave up"; exit 1; }; sleep 10; done
   $PY e452/parse452.py > e452/score452.txt 2>&1; say "e452: parsed exit $?"; tail -3 e452/score452.txt; python3 e455/merge455.py b > e455/merge455b.txt 2>&1; cat e455/merge455b.txt; grep -q "second round: yes" e455/merge455b.txt && put c8_e455b_round2.sh;;
H) until over c8_e455b_round2.sh; do late 12272030 && { say "stage H: gave up"; exit 1; }; sleep 10; done
   $PY e455/eval455.py _m448 _r455b > e455/score455b.txt 2>&1; say "e455b: scored exit $?"; cat e455/score455b.txt;;
esac
