#!/bin/bash
# Scores the choices on the labelled tasks when both queue jobs have ended. Written with Claude.
cd "$(dirname "$0")" || exit 1; PY=../../.venv5/bin/python
for j in 03_v_q35 04_v_q3; do until grep -q "gpuq: $j exit" run214.log || ! tmux ls 2> /dev/null | grep -qE "^(gq0|gq1):"; do sleep 5; done; done; date +%T
for m in "q35" "q3" "q35 q3"; do echo "== E214, labelled, $m"; $PY eval214.py val v.jsonl $(for x in $m; do echo v_$x.jsonl; done) 2>&1 | cut -c1-230; done
