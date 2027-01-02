#!/bin/bash
# Version 95, first half: notebook source with the given parts, collect all three lists with the saved answers (strict: every answer must be there), CSV, comparison with version 94, list for the blind reading. Usage: first95.sh PART [PART ...]. No GPU. Written with Claude.
cd "$(dirname "$0")" || exit 1; export OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= TAG=_v95; PY="../../.venv5/bin/python -W ignore"
python3 make95.py "$@" || exit 1
mkdir -p old95; for f in reuse95; do [ -e $f ] && mv $f old95/$f.$(date +%d%H%M%S); done; mkdir -p reuse95
cd ../v89nb; p=(); SRC=../v95nb/nb95_src.py REUSE=../v95nb/reuse95 $PY collect89.py test strict > cache/log_v95_test.log 2>&1 & p+=($!)
for m in style orig; do SRC=../v95nb/nb95_src.py $PY collect89.py $m > cache/log_v95_$m.log 2>&1 & p+=($!); done; bad=0; for x in ${p[@]}; do wait $x || bad=1; done
for m in test style orig; do echo "$m: $(grep 'missing:' cache/log_v95_$m.log)"; done; [ $bad = 0 ] || { tail -n 5 cache/log_v95_*.log; exit 1; }
cp tmp89_test_v95/submission.csv ../submission-v95.csv; md5sum ../submission-v95.csv; ls -la ../v95nb/reuse95 | cut -c25-120
$PY score89.py 3 "J P R T U G" 2>&1 | grep -v '^Loaded\|^Reworded\|fixes match\|SyntaxWarning\|got imports\|^comparisons' | cut -c1-600
python3 ../v95nb/diff95.py ../submission-v95.csv ../v95nb/read95/changed95.json; date
