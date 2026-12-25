#!/bin/bash
# Version 100, first half: notebook source, collect all three lists with the saved answers (strict: every answer must be there), CSV, comparison with version 99, list for the blind reading. No GPU. Written with Claude.
cd "$(dirname "$0")" || exit 1; export OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= TAG=_v100; PY="../../.venv5/bin/python -W ignore"
python3 make100.py || exit 1
mkdir -p old100; [ -e reuse100 ] && mv reuse100 old100/reuse100.$(date +%d%H%M%S); mkdir -p reuse100 read100
cd ../v89nb; p=(); SRC=../v100nb/nb100_src.py REUSE=../v100nb/reuse100 $PY collect89.py test strict > cache/log_v100_test.log 2>&1 & p+=($!)
for m in style orig; do SRC=../v100nb/nb100_src.py $PY collect89.py $m > cache/log_v100_$m.log 2>&1 & p+=($!); done; bad=0; for x in ${p[@]}; do wait $x || bad=1; done
for m in test style orig; do echo "$m: $(grep 'missing:' cache/log_v100_$m.log) $(grep 'try every step' cache/log_v100_$m.log)"; tail -n 1 cache/log_v100_$m.log | cut -c1-220; done; [ $bad = 0 ] || { tail -n 5 cache/log_v100_*.log; exit 1; }
cp tmp89_test_v100/submission.csv ../submission-v100.csv; md5sum ../submission-v100.csv; ls ../v100nb/reuse100 | wc -l
python3 ../v100nb/diff100.py ../submission-v100.csv ../v100nb/read100/changed100.json; date
