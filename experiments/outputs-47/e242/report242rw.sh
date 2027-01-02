#!/bin/bash
# Waits for the veto answers of both models on the test pairs (whatever the queue number of the jobs), lists the changes of the three rules and prepares the blind reading. Written with Claude.
cd "$(dirname "$0")" || exit 1
for m in q35 q3; do until grep -q "gpuq: [^ ]*_V_test_$m exit" ../e214/run214.log; do sleep 3; done; grep "gpuq: [^ ]*_V_test_$m exit" ../e214/run214.log; done
wc -l test_rw_q35.jsonl test_rw_q3.jsonl; ../../.venv5/bin/python eval242.py test_rw.jsonl test_rw_q35.jsonl test_rw_q3.jsonl 2>&1 | grep -v "^Loaded\|^Reworded\|fixes match\|SyntaxWarning\|got imports"
python3 blind.py test_rw.jsonl.changes.json blind_test
../../.venv5/bin/python ../e248/reading248.py ../e242/test_rw.jsonl.changes.json 2>&1 | grep -v "^Loaded\|^Reworded\|fixes match\|SyntaxWarning\|got imports"
