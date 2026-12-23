#!/bin/bash
# Waits for the two tests with long reasoning and scores them next to the same prompts with the usual limit. Written with Claude.
cd "$(dirname "$0")"; until grep -q "gpuq: 02d_k16_q35 exit" ../e214/run214.log; do sleep 3; done
echo "== choice, 6,144 tokens"; ../../.venv5/bin/python ../e214/eval214.py known ../e214/k.jsonl ../e214/k_q35.jsonl 2>&1 | tail -1
echo "== choice, 16,384 tokens"; ../../.venv5/bin/python ../e214/eval214.py known k16.jsonl k16_q35.jsonl 2>&1 | grep -v "^Loaded\|^Reworded\|fixes match"
until grep -q "gpuq: 02e_ES16_q35 exit" ../e214/run214.log; do sleep 3; done; ../../.venv5/bin/python eval223.py 2>&1 | grep -v "^Loaded\|^Reworded\|fixes match"
