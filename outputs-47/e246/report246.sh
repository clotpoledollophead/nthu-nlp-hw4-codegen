#!/bin/bash
# Waits for the second answers of both models on the test, merges them and prepares the blind reading. Written with Claude.
cd "$(dirname "$0")" || exit 1
for j in second35_0 second35_1 second3_0 second3_1; do until grep -q "gpuq: [^ ]*_$j exit" ../e214/run214.log; do sleep 3; done; grep "gpuq: [^ ]*_$j exit" ../e214/run214.log; done
../../.venv5/bin/python eval246.py 2>&1 | grep -v "^Loaded\|^Reworded\|fixes match\|SyntaxWarning" | cut -c1-400; cd ../e242 && python3 blind.py ../e246/changes_test.json ../e246/blind_test
