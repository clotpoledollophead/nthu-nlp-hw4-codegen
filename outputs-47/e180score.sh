#!/bin/bash
# E180 routed (extracted rules) and E179r (full guide, routed tasks only), each as swap-c7 / swap-sc / swap-both.
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47; mkdir -p e180; P=../.venv5/bin/python
$P e180merge.py e180 e180m 42 520 666; $P e180merge.py e179 e179m 42 520 666 2>&1 | tail -2
for t in e180m e179m; do
  echo "$t-c7 raw-21_v21t-sc-s{s}.jsonl raw-21_$t-c7-s{s}.jsonl"; echo "$t-sc raw-21_$t-sc-s{s}.jsonl raw-21_v21t-c7-s{s}.jsonl"
  echo "$t-both raw-21_$t-sc-s{s}.jsonl raw-21_$t-c7-s{s}.jsonl"
done | xargs -P 6 -L 1 bash -c 'GRID=0 SC_FILE=$1 C7_FILE=$2 ../.venv5/bin/python e176grid47.py 42 520 666 > e180/$0.log 2>&1'
for f in e180/*.log; do echo "$(basename $f .log) $(grep ^BASE $f | sed 's/.*: //')"; done
