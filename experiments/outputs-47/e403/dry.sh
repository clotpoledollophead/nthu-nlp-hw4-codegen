#!/bin/bash
# E403: collects the source in which the quick comparison also shows calls with the same result; says how many prompts have no answer yet. No GPU. Usage: dry.sh TAG MODES... (env ASK399: list of comparisons). Written with Claude.
cd "$(dirname "$0")/../v89nb" || exit 1; export OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= TAG=${1:-_c5} SRC=../e403/src403.py; shift; p=()
for m in "$@"; do ../../.venv5/bin/python -W ignore collect89.py $m > cache/log${TAG}_$m.log 2>&1 & p+=($!); done; for x in ${p[@]}; do wait $x || echo "a list failed"; done
for m in "$@"; do echo "$m: $(grep 'missing:' cache/log${TAG}_$m.log)"; tail -n 1 cache/log${TAG}_$m.log | cut -c1-300; done; date '+%T'
