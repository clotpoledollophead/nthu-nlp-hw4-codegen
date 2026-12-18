#!/bin/bash
# E178: each new model's pool replaces the 7B (Seed + new) or Seed-Coder (new + 7B) in the 53c vote; seeds 42/520/666.
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47; mkdir -p e178
for n in Nemotron-Cascade-8B granite-4.2-8b MiMo-V2.6-Distill-Qwen-9B; do
  echo "$n rep7b raw-21_v21t-sc-s{s}.jsonl raw-21_e178-$n-s{s}.jsonl"
  echo "$n repsc raw-21_e178-$n-s{s}.jsonl raw-21_v21t-c7-s{s}.jsonl"
done | xargs -P 6 -L 1 bash -c 'GRID=0 SC_FILE=$2 C7_FILE=$3 ../.venv5/bin/python e176grid47.py 42 520 666 > e178/$0-$1.log 2>&1'
for f in e178/*.log; do echo "$(basename $f .log) $(grep ^BASE $f | sed 's/.*: //')"; done
for n in Nemotron-Cascade-8B granite-4.2-8b MiMo-V2.6-Distill-Qwen-9B; do grep -h "pass@\|greedy\|vote" ../outputs-21/e178-$n-s42.log | tail -2; done
