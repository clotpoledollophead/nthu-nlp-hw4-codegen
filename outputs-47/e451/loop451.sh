#!/bin/bash
# E451: as soon as an answer file is complete, its programs run on the CPU; the scoring runs after every file. Ends when all seven files are done or at 12:00. Written with Claude.
cd "$(dirname "$0")" || exit 1; export OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= DROP="143 159 452 857 838"; PY="../../.venv5/bin/python -W ignore"
while [ "$(date +%m%d%H%M)" -lt 12271200 ]; do
  left=0; new=0
  for f in "file7 577" "calls7 577" "train7 2885" "file3 577" "calls3 577" "file35 577" "calls35 577"; do set -- $f
    [ -s shares_$1.json ] && continue; left=$((left + 1)); [ -s raw_$1.jsonl ] && [ "$(wc -l < raw_$1.jsonl)" -ge $2 ] || continue
    $PY shares451.py raw_$1.jsonl shares_$1.json programs_$1.json > shares_$1.log 2>&1; echo "$(date '+%m-%d %H:%M') e451: shares $1 exit $?" | tee -a ../status.log; new=1; left=$((left - 1))
  done
  [ $new = 1 ] && { echo "### $(date '+%m-%d %H:%M')" >> score451.txt; $PY eval451.py >> score451.txt 2>&1; echo "$(date '+%m-%d %H:%M') e451: scored exit $?"; }
  [ $left = 0 ] && { echo "all files done"; exit 0; }
  sleep 10
done
