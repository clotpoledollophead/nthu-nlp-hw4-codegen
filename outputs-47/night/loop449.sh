#!/bin/bash
# Scores E449 when its slower looks are there, and once more when the likelihoods of all three models (E441) are complete. CPU only, ends at 07:00. Written with Claude.
cd "$(dirname "$0")/.." || exit 1; export OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=
run() { echo "### $(date '+%m-%d %H:%M') $1" >> night/e449.txt; ../.venv5/bin/python -W ignore night/eval449.py >> night/e449.txt 2>&1; echo "$(date '+%m-%d %H:%M') night: scored e449 ($1) exit $?" | tee -a night/loop.log >> status.log; }
full() { [ -s "$1" ] && [ "$(wc -l < "$1")" -ge "$2" ]; }
until grep -q "gpuq: a2xx_e449_slower_look.sh exit" e214/run214.log; do [ "$(date +%m%d%H%M)" -ge 12270700 ] && exit 0; sleep 10; done; run "Coder-7B's likelihood"
until full e441/out_q35.jsonl 7262 && full e441/out_q3.jsonl 7262; do [ "$(date +%m%d%H%M)" -ge 12270700 ] && exit 0; sleep 10; done; run "with the likelihood of all three models"
