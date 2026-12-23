#!/bin/bash
# Waits for the answers of one part (lab|test) from both models, then scores them. Written with Claude.
cd "$(dirname "$0")" || exit 1
for m in q35 q3; do until grep -q "gpuq: 02c6e._V_$1_$m exit" ../e214/run214.log; do sleep 3; done; grep "gpuq: 02c6e._V_$1_$m exit" ../e214/run214.log; done
wc -l $1_q35.jsonl $1_q3.jsonl; ../../.venv5/bin/python eval242.py $1.jsonl $1_q35.jsonl $1_q3.jsonl 2>&1 | grep -v "^Loaded\|^Reworded\|fixes match\|SyntaxWarning\|got imports"
