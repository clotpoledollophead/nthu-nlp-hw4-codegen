#!/bin/bash
# Waits for both halves of one part (lab|test) of the double check, then scores it. Written with Claude.
cd "$(dirname "$0")" || exit 1
for i in 0 1; do until grep -q "gpuq: [^ ]*_dc_$1_$i exit" ../e214/run214.log; do sleep 3; done; grep "gpuq: [^ ]*_dc_$1_$i exit" ../e214/run214.log; done
../../.venv5/bin/python eval244.py $1 $1_q35.0.jsonl $1_q35.1.jsonl 2>&1 | grep -v "^Loaded\|^Reworded\|fixes match\|SyntaxWarning"
