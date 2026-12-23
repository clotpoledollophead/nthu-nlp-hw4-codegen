#!/bin/bash
# Scores the choices with examples and guide on the known tasks when both queue jobs have ended. Written with Claude.
cd "$(dirname "$0")" || exit 1; PY=../../.venv5/bin/python
for j in 03_kb_q35 04_kb_q3; do until grep -q "gpuq: $j exit" run214.log || ! tmux ls 2> /dev/null | grep -qE "^(gq0|gq1):"; do sleep 4; done; done; date +%T
for m in "q35" "q3" "q35 q3"; do echo "== choice with examples and guide, known, $m"; $PY eval214.py known kb.jsonl $(for x in $m; do echo kb_$x.jsonl; done) 2>&1 | cut -c1-200; done
