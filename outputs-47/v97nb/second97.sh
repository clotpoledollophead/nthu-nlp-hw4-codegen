#!/bin/bash
# Version 97, second half (measured97.json and text97.json exist): numbers, notebook, execution with the saved answers (about 9 minutes, no GPU), checks. Written with Claude.
cd "$(dirname "$0")" || exit 1; export OPENBLAS_NUM_THREADS=1; PY="../../.venv5/bin/python -W ignore"
$PY numbers97.py > numbers.log 2>&1 || { tail -n 5 numbers.log; exit 1; }
$PY build97.py nb97.ipynb && ./exec97.sh && $PY verify97.py nb97_executed.ipynb && cp nb97_executed.ipynb nb97_final.ipynb && md5sum nb97_final.ipynb run_nb/submission.csv ../submission-v97.csv; date
