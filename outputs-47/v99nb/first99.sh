#!/bin/bash
# Version 99, first half: notebook source, collect all three lists with the saved answers (strict: every answer must be there), CSV, comparison with version 98, list for the blind reading. No GPU. Written with Claude.
cd "$(dirname "$0")" || exit 1; export OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= TAG=_v99; PY="../../.venv5/bin/python -W ignore"
python3 make99.py || exit 1
mkdir -p old99; [ -e reuse99 ] && mv reuse99 old99/reuse99.$(date +%d%H%M%S); mkdir -p reuse99 read99
cd ../v89nb; p=(); SRC=../v99nb/nb99_src.py REUSE=../v99nb/reuse99 $PY collect89.py test strict > cache/log_v99_test.log 2>&1 & p+=($!)
for m in style orig; do SRC=../v99nb/nb99_src.py $PY collect89.py $m > cache/log_v99_$m.log 2>&1 & p+=($!); done; bad=0; for x in ${p[@]}; do wait $x || bad=1; done
for m in test style orig; do echo "$m: $(grep 'missing:' cache/log_v99_$m.log) $(grep 'try every step' cache/log_v99_$m.log)"; tail -n 1 cache/log_v99_$m.log | cut -c1-220; done; [ $bad = 0 ] || { tail -n 5 cache/log_v99_*.log; exit 1; }
cp tmp89_test_v99/submission.csv ../submission-v99.csv; md5sum ../submission-v99.csv; ls ../v99nb/reuse99 | wc -l
python3 ../v99nb/diff99.py ../submission-v99.csv ../v99nb/read99/changed99.json; date
