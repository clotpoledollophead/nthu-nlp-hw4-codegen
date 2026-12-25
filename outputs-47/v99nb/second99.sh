#!/bin/bash
# Version 99, second half (measured99.json and text99.json exist): numbers, notebook, execution with the saved answers (about 9 minutes, no GPU), checks. Written with Claude.
cd "$(dirname "$0")" || exit 1; export OPENBLAS_NUM_THREADS=1; PY="../../.venv5/bin/python -W ignore"
$PY numbers99.py > numbers.log 2>&1 || { tail -n 5 numbers.log; exit 1; }
$PY build99.py nb99.ipynb && ./exec99.sh && $PY verify99.py nb99_executed.ipynb && cp nb99_executed.ipynb nb99_final.ipynb && md5sum nb99_final.ipynb run_nb/submission.csv ../submission-v99.csv; date
