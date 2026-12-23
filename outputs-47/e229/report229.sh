#!/bin/bash
# Waits for the three cheap-signal jobs, then scores them alone and in the learned vote. Written with Claude.
cd "$(dirname "$0")"; for j in 02ca_probe_q35 02cb_probe_q3 02cc_probe_7b 02b_orig_kb_q35 02c_vb_q35; do until grep -q "gpuq: $j exit" ../e214/run214.log; do sleep 3; done; grep "gpuq: $j exit" ../e214/run214.log; done
../../.venv5/bin/python eval229.py stack es3 es35 kb 2>&1 | grep -v "^Loaded\|^Reworded\|fixes match"
