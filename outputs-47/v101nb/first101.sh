#!/bin/bash
# Version 101, first half: notebook source, collect all three lists with the saved answers (strict: every answer must be there), CSV, comparison with version 100, list for the blind reading. No GPU. Written with Claude.
cd "$(dirname "$0")" || exit 1; export OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= TAG=_v101; PY="../../.venv5/bin/python -W ignore"
python3 make101.py || exit 1
mkdir -p old101; [ -e reuse101 ] && mv reuse101 old101/reuse101.$(date +%d%H%M%S); mkdir -p reuse101 read101
cd ../v89nb; p=(); SRC=../v101nb/nb101_src.py REUSE=../v101nb/reuse101 $PY collect89.py test strict > cache/log_v101_test.log 2>&1 & p+=($!)
for m in style orig; do SRC=../v101nb/nb101_src.py $PY collect89.py $m > cache/log_v101_$m.log 2>&1 & p+=($!); done; bad=0; for x in ${p[@]}; do wait $x || bad=1; done
for m in test style orig; do echo "$m: $(grep 'missing:' cache/log_v101_$m.log) $(grep 'try every step' cache/log_v101_$m.log)"; tail -n 1 cache/log_v101_$m.log | cut -c1-220; done; [ $bad = 0 ] || { tail -n 5 cache/log_v101_*.log; exit 1; }
cp tmp89_test_v101/submission.csv ../submission-v101.csv; md5sum ../submission-v101.csv; ls ../v101nb/reuse101 | wc -l
python3 ../v101nb/diff101.py ../submission-v101.csv ../v101nb/read101/changed101.json; date
