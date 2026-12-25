#!/bin/bash
# Version 96, first half: notebook source with the given parts, collect all three lists with the saved answers (strict: every answer must be there), comparison with submission-v96.csv (../e333/csv333.py). Usage: first96.sh LIMIT agree|sum [T]. No GPU. Written with Claude.
cd "$(dirname "$0")" || exit 1; export OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= TAG=_v96; PY="../../.venv5/bin/python -W ignore"
python3 make96.py "$@" || exit 1
mkdir -p old96; for f in reuse96; do [ -e $f ] && mv $f old96/$f.$(date +%d%H%M%S); done; mkdir -p reuse96
cd ../v89nb; p=(); SRC=../v96nb/nb96_src.py REUSE=../v96nb/reuse96 $PY collect89.py test strict > cache/log_v96_test.log 2>&1 & p+=($!)
for m in style orig; do SRC=../v96nb/nb96_src.py $PY collect89.py $m > cache/log_v96_$m.log 2>&1 & p+=($!); done; bad=0; for x in ${p[@]}; do wait $x || bad=1; done
for m in test style orig; do echo "$m: $(grep 'missing:' cache/log_v96_$m.log)"; done; [ $bad = 0 ] || { tail -n 5 cache/log_v96_*.log; exit 1; }
cp tmp89_test_v96/submission.csv ../v96nb/submission_nb.csv; md5sum ../v96nb/submission_nb.csv ../submission-v96.csv; cmp ../v96nb/submission_nb.csv ../submission-v96.csv && echo "the notebook gives the same CSV"; for m in test style orig; do tail -n 1 cache/log_v96_$m.log | cut -c1-300; done; ls ../v96nb/reuse96 | wc -l; date
