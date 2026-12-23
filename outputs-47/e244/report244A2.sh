#!/bin/bash
# Waits for the double check of the disputed rewritten test tasks (part A), lists the changes and measures them with the blind reading of E248. Written with Claude.
cd "$(dirname "$0")" || exit 1
for i in 0 1; do until grep -q "gpuq: 02c6e1zzw1bzjhea_dcA_test_$i exit" ../e214/run214.log; do sleep 3; done; grep "gpuq: 02c6e1zzw1bzjhea_dcA_test_$i exit" ../e214/run214.log; done
../../.venv5/bin/python eval244.py test test_q35.A0.jsonl test_q35.A1.jsonl 2>&1 | grep -v "^Loaded\|^Reworded\|fixes match\|SyntaxWarning" | cut -c1-700
cp changes_test.json changes_testA.json; ../../.venv5/bin/python ../e248/reading248.py ../e244/changes_testA.json 2>&1 | grep -v "^Loaded\|^Reworded\|fixes match\|SyntaxWarning\|got imports"
