#!/bin/bash
# When both E216 jobs have ended: applies the rule that was fixed beforehand (pick216.py) and puts the labelled test of the chosen prompt into the GPU queue. Written with Claude.
cd "$(dirname "$0")" || exit 1; PY=../../.venv5/bin/python; L=../e214/run214.log
for j in 01_e216_q35 02_e216_q3; do until grep -q "gpuq: $j exit" $L; do sleep 2; done; done
for m in q35 q3; do $PY eval216.py $m known_$m.jsonl > final216_$m.txt 2>&1 & done; wait
k=$($PY pick216.py 2> pick216.err | tail -1); tail -1 pick216.err
if [ -n "$k" ]; then
  for m in q35 q3; do V=Q3; [ $m = q35 ] && V=Q35; echo "\$VP ../e213/worker.py ../e216/lab_$k.jsonl ../e216/lab_${k}_$m.jsonl 0 1 9216 \$$V" > /tmp/lab216_$m.$$; mv /tmp/lab216_$m.$$ ../e214/q/03aa_lab_$m; done
  echo "$(date '+%m-%d %H:%M') E216: kind $k passes on the known tasks, labelled test queued" | tee -a ../status.log
else echo "$(date '+%m-%d %H:%M') E216: no kind passes" | tee -a ../status.log; fi
for m in q35 q3; do echo "== $m"; grep -v "^Loaded\|^Reworded\|fixes match" final216_$m.txt; done; ls ../e214/q | head -5
