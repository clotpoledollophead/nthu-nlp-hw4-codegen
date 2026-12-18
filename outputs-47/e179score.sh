#!/bin/bash
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47; mkdir -p e179
printf '%s\n' "swap-c7 raw-21_v21t-sc-s{s}.jsonl raw-21_e179-c7-s{s}.jsonl" "swap-sc raw-21_e179-sc-s{s}.jsonl raw-21_v21t-c7-s{s}.jsonl" \
  "swap-both raw-21_e179-sc-s{s}.jsonl raw-21_e179-c7-s{s}.jsonl" "53c raw-21_v21t-sc-s{s}.jsonl raw-21_v21t-c7-s{s}.jsonl" |
  xargs -P 4 -L 1 bash -c 'GRID=0 SC_FILE=$1 C7_FILE=$2 ../.venv5/bin/python e176grid47.py 42 520 666 > e179/$0.log 2>&1'
for f in e179/*.log; do echo "$(basename $f .log) $(grep ^BASE $f | sed 's/.*: //')"; done
