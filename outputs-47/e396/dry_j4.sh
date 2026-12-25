#!/bin/bash
# E396 + E399: collects the source with the slower looks (T and TP) for every close comparison of the short descriptions, with the quick comparison on up to four calls (J4); says how many prompts have no answer yet. No GPU. Usage: dry_j4.sh TAG MODES... Written with Claude.
cd "$(dirname "$0")/../v89nb" || exit 1; export OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= TAG=${1:-_ej} SRC=../e396/src_c2j4.py; shift; p=()
for m in "$@"; do ../../.venv5/bin/python -W ignore collect89.py $m > cache/log${TAG}_$m.log 2>&1 & p+=($!); done; for x in ${p[@]}; do wait $x || echo "a list failed"; done
for m in "$@"; do echo "$m: $(grep 'missing:' cache/log${TAG}_$m.log)"; grep "are close\|slower look" cache/log${TAG}_$m.log | cut -c1-200; tail -n 1 cache/log${TAG}_$m.log | cut -c1-300; done; date '+%T'
