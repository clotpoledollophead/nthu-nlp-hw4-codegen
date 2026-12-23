#!/bin/bash
# Waits for the last of the first-stage signals (second look and choices on both labelled sets), then scores the learned vote. Written with Claude.
cd "$(dirname "$0")"; for j in 01c_orig_ES_q3 01c_orig_ES_q35 02b_orig_kb_q35 02c_vb_q35; do until grep -q "gpuq: $j exit" ../e214/run214.log; do sleep 3; done; grep "gpuq: $j exit" ../e214/run214.log; done
../../.venv5/bin/python signals222.py 2>&1 | grep -v "^Loaded\|^Reworded\|fixes match"
