#!/bin/bash
# E397: collects the shares of all results among the plain programs for the lists named (no GPU). Written with Claude.
cd "$(dirname "$0")/../v89nb" || exit 1; export OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= TAG=_sh SRC=../e397/src397.py SHARES397=$PWD/../e397/shares; p=()
for m in "$@"; do ../../.venv5/bin/python -W ignore collect89.py $m > cache/log_sh_$m.log 2>&1 & p+=($!); done; for x in ${p[@]}; do wait $x || echo "a list failed"; done
for m in "$@"; do echo "$m: $(grep 'missing:' cache/log_sh_$m.log | cut -c1-200)"; tail -n 1 cache/log_sh_$m.log | cut -c1-200; done; date; ls -la ../e397
