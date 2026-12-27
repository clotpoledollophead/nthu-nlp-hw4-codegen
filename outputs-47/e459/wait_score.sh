#!/bin/bash
# Scores E459 when both judges are done. Written with Claude.
cd "$(dirname "$0")/.." || exit 1; until grep -q "b5_e459.sh exit" e214/run214.log; do [ "$(date +%m%d%H%M)" -ge 12271700 ] && exit 1; sleep 10; done
../.venv5/bin/python -W ignore e459/eval459.py > e459/score459.txt 2>&1; echo "$(date '+%m-%d %H:%M') e459: scored exit $?" | tee -a status.log; cat e459/score459.txt
