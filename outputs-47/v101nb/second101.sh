#!/bin/bash
# Version 101, second half (measured101.json and text101.json exist): numbers, notebook, execution with the saved answers (about 9 minutes, no GPU), checks. Written with Claude.
cd "$(dirname "$0")" || exit 1; export OPENBLAS_NUM_THREADS=1; PY="../../.venv5/bin/python -W ignore"
$PY numbers101.py > numbers.log 2>&1 || { tail -n 5 numbers.log; exit 1; }
$PY build101.py nb101.ipynb && ./exec101.sh && $PY verify101.py nb101_executed.ipynb && cp nb101_executed.ipynb nb101_final.ipynb && md5sum nb101_final.ipynb run_nb/submission.csv ../submission-v101.csv; date
