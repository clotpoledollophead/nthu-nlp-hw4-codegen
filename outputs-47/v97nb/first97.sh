#!/bin/bash
# Version 97, first half: notebook source with the given parts, collect all three lists with the saved answers (strict: every answer must be there), CSV, comparison with version 95, list for the blind reading. Usage: first97.sh PART [PART ...]. No GPU. Written with Claude.
cd "$(dirname "$0")" || exit 1; export OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= TAG=_v97; PY="../../.venv5/bin/python -W ignore"
python3 make97.py "$@" || exit 1
mkdir -p old97; for f in reuse97; do [ -e $f ] && mv $f old97/$f.$(date +%d%H%M%S); done; mkdir -p reuse97
cd ../v89nb; p=(); SRC=../v97nb/nb97_src.py REUSE=../v97nb/reuse97 $PY collect89.py test strict > cache/log_v97_test.log 2>&1 & p+=($!)
for m in style orig; do SRC=../v97nb/nb97_src.py $PY collect89.py $m > cache/log_v97_$m.log 2>&1 & p+=($!); done; bad=0; for x in ${p[@]}; do wait $x || bad=1; done
for m in test style orig; do echo "$m: $(grep 'missing:' cache/log_v97_$m.log)"; done; [ $bad = 0 ] || { tail -n 5 cache/log_v97_*.log; exit 1; }
cp tmp89_test_v97/submission.csv ../submission-v97.csv; md5sum ../submission-v97.csv; ls -la ../v97nb/reuse97 | cut -c25-120
$PY score89.py 3 "J P R T U G" 2>&1 | grep -v '^Loaded\|^Reworded\|fixes match\|SyntaxWarning\|got imports\|^comparisons' | cut -c1-600
python3 ../v97nb/diff97.py ../submission-v97.csv ../v97nb/read97/changed97.json; date
