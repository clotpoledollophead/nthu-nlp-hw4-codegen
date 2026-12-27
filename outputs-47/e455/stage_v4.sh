#!/bin/bash
# Stages after 11:22 (12-27): known tasks first. S453: scores E453 on the known tasks; S459: puts Qwen3-8B's part of E459 into the queue when the first part has started, then scores; C455: scores E455 a. Written with Claude.
cd "$(dirname "$0")/.." || exit 1; O=$PWD; export OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= DROP="143 159 452 857 838"; PY="$O/../.venv5/bin/python -W ignore"; Q=$O/e214/q; LOG=$O/e214/run214.log
say() { echo "$(date '+%m-%d %H:%M') $*" | tee -a status.log; }; put() { cp e455/jobs/$1 $Q/.$1.new && chmod +x $Q/.$1.new && mv $Q/.$1.new $Q/$1 && say "queued: $1"; }
over() { grep -q "$1 exit" $LOG; }; late() { [ "$(date +%m%d%H%M)" -ge "$1" ]; }
case $1 in
S453) until over a9_e453_judge35.sh && over a9_e453_judge3.sh; do late 12271500 && { say "S453: gave up"; exit 1; }; sleep 5; done
   $PY e453/eval453.py > e453/score453.txt 2>&1; say "e453: scored exit $?"; cat e453/score453.txt;;
S459) until over b5_e459_a.sh && over b6_e459_b.sh; do late 12271700 && { say "S459: gave up"; exit 1; }; sleep 5; done
   $PY e459/eval459.py > e459/score459.txt 2>&1; say "e459: scored exit $?"; cat e459/score459.txt;;
C455) until over b5y_e455a_round2.sh; do late 12271700 && { say "C455: gave up"; exit 1; }; sleep 5; done
   $PY e455/eval455.py _m448 _r455a > e455/score455a.txt 2>&1; say "e455a: scored exit $?"; cat e455/score455a.txt;;
esac
