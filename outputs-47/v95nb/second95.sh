#!/bin/bash
# Version 95, second half (after the blind reading: read95/verdicts95.json and measured95.json exist): numbers, notebook, execution with the saved answers (about 9 minutes, no GPU), checks. Written with Claude.
cd "$(dirname "$0")" || exit 1; export OPENBLAS_NUM_THREADS=1; PY="../../.venv5/bin/python -W ignore"
TAG=_v95 $PY numbers95.py > numbers.log 2>&1 || { tail -n 5 numbers.log; exit 1; }
$PY build95.py nb95.ipynb && ./exec95.sh && $PY verify95.py nb95_executed.ipynb && cp nb95_executed.ipynb nb95_final.ipynb && md5sum nb95_final.ipynb run_nb/submission.csv ../submission-v95.csv; date
