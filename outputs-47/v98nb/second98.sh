#!/bin/bash
# Version 98, second half (measured98.json and text98.json exist): numbers, notebook, execution with the saved answers (about 9 minutes, no GPU), checks. Written with Claude.
cd "$(dirname "$0")" || exit 1; export OPENBLAS_NUM_THREADS=1; PY="../../.venv5/bin/python -W ignore"
$PY numbers98.py > numbers.log 2>&1 || { tail -n 5 numbers.log; exit 1; }
$PY build98.py nb98.ipynb && ./exec98.sh && $PY verify98.py nb98_executed.ipynb && cp nb98_executed.ipynb nb98_final.ipynb && md5sum nb98_final.ipynb run_nb/submission.csv ../submission-v98.csv; date
