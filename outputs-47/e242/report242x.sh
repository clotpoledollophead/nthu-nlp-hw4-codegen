#!/bin/bash
# Waits for the answers about the extra challengers (labelled tasks), then scores both parts together. Written with Claude.
cd "$(dirname "$0")" || exit 1
for j in 02c6e1_V_lab_q35 02c6e2_V_lab_q3 02c6e5_V_lab2_q35 02c6e6_V_lab2_q3; do until grep -q "gpuq: $j exit" ../e214/run214.log; do sleep 3; done; grep "gpuq: $j exit" ../e214/run214.log; done
wc -l lab2_q35.jsonl lab2_q3.jsonl; ../../.venv5/bin/python eval242.py lab.jsonl,lab2.jsonl lab_q35.jsonl lab_q3.jsonl lab2_q35.jsonl lab2_q3.jsonl 2>&1 | grep -v "^Loaded\|^Reworded\|fixes match\|SyntaxWarning\|got imports"
