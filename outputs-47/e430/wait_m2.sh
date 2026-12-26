#!/bin/bash
# Waits until the three missing program forms of rule M2 are complete, scores them and evaluates the rule. Written with Claude.
cd "$(dirname "$0")/.."; export OPENBLAS_NUM_THREADS=1; n() { wc -l < e430/raw_$1.jsonl 2>/dev/null || echo 0; }
while [ "$(n rand_middle)" -lt 2885 ] || [ "$(n quirk)" -lt 2885 ] || [ "$(n hundred)" -lt 577 ]; do sleep 20; done; sleep 5
p=(); for f in rand_middle quirk hundred; do CUDA_VISIBLE_DEVICES= ../.venv5/bin/python -W ignore e430/shares430.py def e430/raw_$f.jsonl e430/shares_$f.json > e430/shares_$f.log 2>&1 & p+=($!); done; for x in ${p[@]}; do wait $x; done; tail -qn1 e430/shares_{rand_middle,quirk,hundred}.log | cut -c1-200
../.venv5/bin/python -W ignore e430/m2_430.py; date '+%H:%M'
