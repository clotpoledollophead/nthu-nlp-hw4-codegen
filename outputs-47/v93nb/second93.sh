#!/bin/bash
# Version 93, second half (after the blind reading: read93/verdicts93.json and measured93.json exist): numbers, notebook, execution with the saved answers (about 9 minutes, no GPU), checks. Written with Claude.
cd "$(dirname "$0")" || exit 1; export OPENBLAS_NUM_THREADS=1; PY="../../.venv5/bin/python -W ignore"
TAG=_v93 $PY numbers93.py > numbers.log 2>&1 || { tail -n 5 numbers.log; exit 1; }
$PY build93.py nb93.ipynb && ./exec93.sh && $PY verify93.py nb93_executed.ipynb && cp nb93_executed.ipynb nb93_final.ipynb && md5sum nb93_final.ipynb run_nb/submission.csv ../submission-v93.csv; date
