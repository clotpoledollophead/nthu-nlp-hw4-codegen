#!/bin/bash
# Version 96, second half (measured96.json and text96.json exist): numbers, notebook, execution with the saved answers (about 9 minutes, no GPU), checks. Written with Claude.
cd "$(dirname "$0")" || exit 1; export OPENBLAS_NUM_THREADS=1; PY="../../.venv5/bin/python -W ignore"
$PY numbers96.py > numbers.log 2>&1 || { tail -n 5 numbers.log; exit 1; }
$PY build96.py nb96.ipynb && ./exec96.sh && $PY verify96.py nb96_executed.ipynb && cp nb96_executed.ipynb nb96_final.ipynb && md5sum nb96_final.ipynb run_nb/submission.csv ../submission-v96.csv; date
