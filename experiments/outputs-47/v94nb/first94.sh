#!/bin/bash
# Version 94, first half: notebook source with the given parts, collect all three lists with the saved answers (strict: every answer must be there), CSV, comparison with version 92, list for the blind reading. Usage: first94.sh PART [PART ...]. No GPU. Written with Claude.
cd "$(dirname "$0")" || exit 1; export OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= TAG=_v94; PY="../../.venv5/bin/python -W ignore"
python3 make94.py "$@" || exit 1
mkdir -p old94; for f in reuse94; do [ -e $f ] && mv $f old94/$f.$(date +%d%H%M%S); done; mkdir -p reuse94
cd ../v89nb; p=(); SRC=../v94nb/nb94_src.py REUSE=../v94nb/reuse94 $PY collect89.py test strict > cache/log_v94_test.log 2>&1 & p+=($!)
for m in style orig; do SRC=../v94nb/nb94_src.py $PY collect89.py $m > cache/log_v94_$m.log 2>&1 & p+=($!); done; bad=0; for x in ${p[@]}; do wait $x || bad=1; done
for m in test style orig; do echo "$m: $(grep 'missing:' cache/log_v94_$m.log)"; done; [ $bad = 0 ] || { tail -n 5 cache/log_v94_*.log; exit 1; }
cp tmp89_test_v94/submission.csv ../submission-v94.csv; md5sum ../submission-v94.csv; ls -la ../v94nb/reuse94 | cut -c25-120
$PY score89.py 3 "J P R T U G" 2>&1 | grep -v '^Loaded\|^Reworded\|fixes match\|SyntaxWarning\|got imports\|^comparisons' | cut -c1-600
python3 ../e338/csv338.py ../submission-v94.csv ../v94nb/read94/final_union.json; date
