#!/bin/bash
# Waits until TwIL's test on the 24 original descriptions and all E215 runs have ended, then prints the scores. Written with Claude.
cd "$(dirname "$0")" || exit 1; PY=../../.venv5/bin/python; L=../e214/run214.log
wait_for() { until grep -q "gpuq: $1 exit" $L 2> /dev/null || ! tmux ls 2> /dev/null | grep -qE "^(gq0|gq1):"; do sleep 5; done; }
if [ "$1" = twil ]; then wait_for 05_twil_known; date +%T; grep twil $L; (cd ../e213; $PY eval0.py o0_twil.jsonl); exit; fi
for j in 30_s27_q35 31_s27_q3 32_t10_q35 33_t10_q3 34_t03_q35 35_t03_q3 40_coder_t04 41_coder_t12; do wait_for $j; done
date +%T; grep "gpuq" $L; $PY eval215.py 2>&1 | grep -v "^Loaded\|^Reworded\|fixes match"
