#!/bin/bash
# Waits for queue job $1 and scores it: $2 = known|val, $3 = questions, $4... = answers. Written with Claude.
cd "$(dirname "$0")"; j=$1; shift; until grep -q "gpuq: $j exit" ../e214/run214.log; do sleep 3; done; grep "gpuq: $j exit" ../e214/run214.log; ../../.venv5/bin/python eval220.py "$@" 2>&1 | grep -v "^Loaded\|^Reworded\|fixes match"
