#!/bin/bash
# E177: score every (Seed T, 7B T) pair with the 53c vote, 8 in parallel. T 1.0 = the 53c pools.
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47; mkdir -p e177
f() { [ "$2" = 1.0 ] && echo "raw-21_v21t-$1-s{s}.jsonl" || echo "raw-21_e177-$1-T$2-s{s}.jsonl"; }
for a in 0.4 0.7 1.0 1.3 1.6; do for b in 0.4 0.7 1.0 1.3 1.6; do echo "$a $b $(f sc $a) $(f c7 $b)"; done; done |
  xargs -P 8 -L 1 bash -c 'GRID=0 SC_FILE=$2 C7_FILE=$3 ../.venv5/bin/python e176grid47.py 42 520 666 > e177/sc$0-c7$1.log 2>&1'
for f in e177/*.log; do echo "$(basename $f .log) $(grep ^BASE $f | sed 's/.*: //')"; done | sort -k4 -g
