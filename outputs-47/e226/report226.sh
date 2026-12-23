#!/bin/bash
# Waits for one E226 job and scores it. Usage: report226.sh QUEUE_NAME orig|style|known. Written with Claude.
cd "$(dirname "$0")"; until grep -q "gpuq: $1 exit" ../e214/run214.log; do sleep 3; done; grep "gpuq: $1 exit" ../e214/run214.log; ../../.venv5/bin/python eval226.py $2 2>&1 | grep -v "^Loaded\|^Reworded\|fixes match"
