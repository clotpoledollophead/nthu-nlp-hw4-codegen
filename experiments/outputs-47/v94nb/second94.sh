#!/bin/bash
# Version 94, second half (after the blind reading: read94/verdicts94.json and measured94.json exist): numbers, notebook, execution with the saved answers (about 9 minutes, no GPU), checks. Written with Claude.
cd "$(dirname "$0")" || exit 1; export OPENBLAS_NUM_THREADS=1; PY="../../.venv5/bin/python -W ignore"
TAG=_v94 $PY numbers94.py > numbers.log 2>&1 || { tail -n 5 numbers.log; exit 1; }
$PY build94.py nb94.ipynb && ./exec94.sh && $PY verify94.py nb94_executed.ipynb && cp nb94_executed.ipynb nb94_final.ipynb && md5sum nb94_final.ipynb run_nb/submission.csv ../submission-v94.csv; date
