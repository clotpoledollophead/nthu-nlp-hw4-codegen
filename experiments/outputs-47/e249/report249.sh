#!/bin/bash
# Waits for the phrase checks of both models on one part (test|style|orig), then scores them. Written with Claude.
cd "$(dirname "$0")" || exit 1
for m in q35 q3; do until grep -q "gpuq: [^ ]*_chk_$1_$m exit" ../e214/run214.log; do sleep 3; done; grep "gpuq: [^ ]*_chk_$1_$m exit" ../e214/run214.log; python3 split249.py $1_both_$m.jsonl; done
for k in list why; do echo "== $k"; ../../.venv5/bin/python eval249.py $1 $1_${k}_q35.jsonl $1_${k}_q3.jsonl 2>&1 | grep -v "^Loaded\|^Reworded\|fixes match\|SyntaxWarning\|got imports"; done
echo "== both wordings, both models"; ../../.venv5/bin/python eval249.py $1 $1_list_q35.jsonl $1_why_q35.jsonl $1_list_q3.jsonl $1_why_q3.jsonl 2>&1 | tail -3
