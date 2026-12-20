#!/bin/bash
# E191: score the Q91 precise / edge / literal pools against 53c on seeds 42 and 520 (the seeds Q91 ran)
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47; mkdir -p e191
{ echo "53c raw-21_v21t-sc-s{s}.jsonl raw-21_v21t-c7-s{s}.jsonl"
  for p in precise edge literal; do
    echo "$p-swap-c7 raw-21_v21t-sc-s{s}.jsonl raw-21_q91-$p-c7-s{s}.jsonl"
    echo "$p-swap-sc raw-21_q91-$p-sc-s{s}.jsonl raw-21_v21t-c7-s{s}.jsonl"
    echo "$p-swap-both raw-21_q91-$p-sc-s{s}.jsonl raw-21_q91-$p-c7-s{s}.jsonl"
  done; } | xargs -P 4 -L 1 bash -c 'GRID=0 SC_FILE=$1 C7_FILE=$2 ../.venv5/bin/python e176grid47.py 42 520 > e191/$0.log 2>&1'
for f in e191/*.log; do echo "$(basename $f .log) $(grep ^BASE $f | sed 's/.*: //')"; done
