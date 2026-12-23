#!/bin/bash
# Waits for the second answers with prompt E (after those with ES), merges all ways and measures them with the blind reading. Written with Claude.
cd "$(dirname "$0")" || exit 1
for j in second3_0 second3_1 second35_0 second35_1 secondE3_0 secondE3_1; do until grep -q "gpuq: [^ ]*_$j exit" ../e214/run214.log; do sleep 3; done; grep "gpuq: [^ ]*_$j exit" ../e214/run214.log; done
../../.venv5/bin/python eval246b.py 2>&1 | grep -v "^Loaded\|^Reworded\|fixes match\|SyntaxWarning\|got imports" | cut -c1-400; ../../.venv5/bin/python ../e248/reading248.py ../e246/changes_b.json 2>&1 | grep -v "^Loaded\|^Reworded\|fixes match\|SyntaxWarning\|got imports"
