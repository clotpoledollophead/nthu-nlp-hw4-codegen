#!/bin/bash
# After the labelled test of prompt kind $1 (queue jobs 03aa_lab_q35 and 03aa_lab_q3): scores it. If the whole vote with equal weights keeps at least 115 of 128 (rule fixed beforehand), the second
# look on the 260 disputed test tasks starts next. Written with Claude.
cd "$(dirname "$0")" || exit 1; K=$1; L=../e214/run214.log
for m in q35 q3; do until grep -q "gpuq: 03aa_lab_$m exit" $L; do sleep 3; done; done
../../.venv5/bin/python decide87.py labelled $K ../e216/lab_${K}_q35.jsonl ../e216/lab_${K}_q3.jsonl 2>&1 | grep -v "^Loaded\|^Reworded\|fixes match" | tee lab_$K.txt
n=$(python3 -c "
import json
r = json.load(open('decide87_labelled_$K.json')); d = dict(w7=1, plain=10, new35=10, new3=10, wc=0, need=None); print(next(x[0] for x in r if x[1] == d))")
echo "equal weights: $n of 128 (vote without the second look: 115)"
if [ "$n" -ge 115 ]; then mv ../e214/hold/02_second* ../e214/q/; echo "$(date '+%m-%d %H:%M') V87: second look ($K) passes on the labelled tasks ($n/128), test run queued" | tee -a ../status.log
else echo "$(date '+%m-%d %H:%M') V87: second look ($K) does not pass on the labelled tasks ($n/128)" | tee -a ../status.log; fi
