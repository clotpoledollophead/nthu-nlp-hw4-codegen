#!/bin/bash
# Waits for the queue job $1 (the checker's training) and prints its scores. Written with Claude.
cd "$(dirname "$0")"; until grep -q "gpuq: $1 exit" ../e214/run214.log; do sleep 3; done; grep -v "warn\|Warn\|Loading" ../e214/taken/$1.log | tail -25 | cut -c1-300; [ -e p219.json ] || exit 1
for m in zero lora; do ../../.venv5/bin/python eval219.py $m > eval219_$m.txt 2>&1 & done; wait; for m in zero lora; do grep -v "^Loaded\|^Reworded\|fixes match" eval219_$m.txt; echo; done
