#!/bin/bash
# E387: collects the source with the second round for the given lists and says how many prompts have no answer yet. No GPU. Written with Claude.
cd "$(dirname "$0")/../v89nb" || exit 1; export OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= TAG=${1:-_r2} SRC=${SRC:-../e387/src387.py}; shift; p=()
for m in "$@"; do ../../.venv5/bin/python -W ignore collect89.py $m > cache/log${TAG}_$m.log 2>&1 & p+=($!); done; for x in ${p[@]}; do wait $x || echo "a list failed"; done
for m in "$@"; do echo "$m: $(grep 'missing:' cache/log${TAG}_$m.log)"; grep "replaced\|second round\|comparisons are close" cache/log${TAG}_$m.log | cut -c1-250; tail -n 2 cache/log${TAG}_$m.log | cut -c1-300; done; date
