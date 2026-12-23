#!/bin/bash
# Waits for the V87 base run in the GPU queue, then compares its file with the earlier versions.
cd "$(dirname "$0")"
until grep -q "gpuq: 02a_base87 exit" ../e214/run214.log; do sleep 3; done
grep "gpuq: 02a_base87" ../e214/run214.log
../../.venv5/bin/python compare_base87.py run_base87/submission.csv
