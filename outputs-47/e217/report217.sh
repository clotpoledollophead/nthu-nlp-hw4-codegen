#!/bin/bash
# Scores one E217 job when it has ended. Usage: report217.sh QUEUE_NAME KIND MODEL. Written with Claude.
cd "$(dirname "$0")" || exit 1
until grep -q "gpuq: $1 exit" ../e214/run214.log || ! tmux ls 2> /dev/null | grep -qE "^(gq0|gq1):"; do sleep 4; done; date +%T
echo "== $2 with $3"; ../../.venv5/bin/python eval217.py $2 $3 2>&1 | grep -v "^Loaded\|^Reworded\|fixes match" | cut -c1-200
