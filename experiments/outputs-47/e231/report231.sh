#!/bin/bash
# Waits for all quick-scoring jobs, then compares every signal. Written with Claude.
cd "$(dirname "$0")"; for j in 02ca_probe_q35 02cb_probe_q3 02cc_probe_7b 02ea_many_q3 02eb_many_7b 02ec_many_q35; do until grep -q "gpuq: $j exit" ../e214/run214.log; do sleep 3; done; grep "gpuq: $j exit" ../e214/run214.log; done
../../.venv5/bin/python eval231.py q35 q3 7b 2>&1 | grep -v "^Loaded\|^Reworded\|fixes match" | cut -c1-260
