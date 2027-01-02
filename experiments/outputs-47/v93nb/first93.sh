#!/bin/bash
# Version 93, first half: notebook source with the given parts, collect all three lists with the saved answers (strict: every answer must be there), CSV, comparison with version 92, list for the blind reading. Usage: first93.sh PART [PART ...]. No GPU. Written with Claude.
cd "$(dirname "$0")" || exit 1; export OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= TAG=_v93; PY="../../.venv5/bin/python -W ignore"
python3 make93.py "$@" || exit 1
mkdir -p old93; for f in reuse93; do [ -e $f ] && mv $f old93/$f.$(date +%d%H%M%S); done; mkdir -p reuse93
cd ../v89nb; p=(); SRC=../v93nb/nb93_src.py REUSE=../v93nb/reuse93 $PY collect89.py test strict > cache/log_v93_test.log 2>&1 & p+=($!)
for m in style orig; do SRC=../v93nb/nb93_src.py $PY collect89.py $m > cache/log_v93_$m.log 2>&1 & p+=($!); done; bad=0; for x in ${p[@]}; do wait $x || bad=1; done
for m in test style orig; do echo "$m: $(grep 'missing:' cache/log_v93_$m.log)"; done; [ $bad = 0 ] || { tail -n 5 cache/log_v93_*.log; exit 1; }
cp tmp89_test_v93/submission.csv ../submission-v93.csv; md5sum ../submission-v93.csv; ls -la ../v93nb/reuse93 | cut -c25-120
$PY score89.py 3 "J P R T U G" 2>&1 | grep -v '^Loaded\|^Reworded\|fixes match\|SyntaxWarning\|got imports\|^comparisons' | cut -c1-600
python3 ../e338/csv338.py ../submission-v93.csv ../v93nb/read93/final_union.json; date
