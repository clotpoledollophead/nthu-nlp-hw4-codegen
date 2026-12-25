#!/bin/bash
# Version 98, first half: notebook source, collect all three lists with the saved answers (strict: every answer must be there), CSV, comparison with version 97, list for the blind reading. No GPU. Written with Claude.
cd "$(dirname "$0")" || exit 1; export OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= TAG=_v98; PY="../../.venv5/bin/python -W ignore"
python3 make98.py || exit 1
mkdir -p old98; [ -e reuse98 ] && mv reuse98 old98/reuse98.$(date +%d%H%M%S); mkdir -p reuse98 read98
cd ../v89nb; p=(); SRC=../v98nb/nb98_src.py REUSE=../v98nb/reuse98 $PY collect89.py test strict > cache/log_v98_test.log 2>&1 & p+=($!)
for m in style orig; do SRC=../v98nb/nb98_src.py $PY collect89.py $m > cache/log_v98_$m.log 2>&1 & p+=($!); done; bad=0; for x in ${p[@]}; do wait $x || bad=1; done
for m in test style orig; do echo "$m: $(grep 'missing:' cache/log_v98_$m.log) $(grep 'try every step' cache/log_v98_$m.log)"; tail -n 1 cache/log_v98_$m.log | cut -c1-220; done; [ $bad = 0 ] || { tail -n 5 cache/log_v98_*.log; exit 1; }
cp tmp89_test_v98/submission.csv ../submission-v98.csv; md5sum ../submission-v98.csv; ls ../v98nb/reuse98 | wc -l
python3 ../v98nb/diff98.py ../submission-v98.csv ../v98nb/read98/changed98.json; date
