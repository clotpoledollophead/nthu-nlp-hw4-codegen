#!/bin/bash
# Scores E216 when both queue jobs have ended. Written with Claude.
cd "$(dirname "$0")" || exit 1; PY=../../.venv5/bin/python; L=../e214/run214.log
for j in 01_e216_q35 02_e216_q3; do until grep -q "gpuq: $j exit" $L || ! tmux ls 2> /dev/null | grep -qE "^(gq0|gq1):"; do sleep 5; done; done; date +%T
for m in q35 q3; do echo "== $m"; $PY eval216.py $m known_$m.jsonl 2>&1 | grep -v "^Loaded\|^Reworded\|fixes match"; done
