#!/bin/bash
# E388: collects the source that asks the question about steps for the short descriptions too; says how many prompts have no answer yet. No GPU. Written with Claude.
cd "$(dirname "$0")/../v89nb" || exit 1; export OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= TAG=${1:-_ss} SRC=../e388/src388.py; shift; p=()
for m in "$@"; do ../../.venv5/bin/python -W ignore collect89.py $m > cache/log${TAG}_$m.log 2>&1 & p+=($!); done; for x in ${p[@]}; do wait $x || echo "a list failed"; done
for m in "$@"; do echo "$m: $(grep 'missing:' cache/log${TAG}_$m.log)"; grep "tell of steps" cache/log${TAG}_$m.log | cut -c1-400; tail -n 1 cache/log${TAG}_$m.log | cut -c1-300; done; date
