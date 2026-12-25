#!/bin/bash
# Version 100, second half (measured100.json and text100.json exist): numbers, notebook, execution with the saved answers (about 9 minutes, no GPU), checks. Written with Claude.
cd "$(dirname "$0")" || exit 1; export OPENBLAS_NUM_THREADS=1; PY="../../.venv5/bin/python -W ignore"
$PY numbers100.py > numbers.log 2>&1 || { tail -n 5 numbers.log; exit 1; }
$PY build100.py nb100.ipynb && ./exec100.sh && $PY verify100.py nb100_executed.ipynb && cp nb100_executed.ipynb nb100_final.ipynb && md5sum nb100_final.ipynb run_nb/submission.csv ../submission-v100.csv; date
