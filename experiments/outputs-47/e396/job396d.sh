#!/bin/bash
# E396 + E399 together: the slower looks (T and TP) that are only needed because the quick comparison sees up to four calls (J4). Starts after the second stage of E399 has ended; the prompts on the lists of the TP job that may still be running (tag _dv) are left to it. Written with Claude.
N=02c6e1zzw1bzjhea_zb_qa99ed_calls399b; until grep -q "gpuq: $N exit" run214.log; do sleep 5; done
unset ASK399; export OPENBLAS_NUM_THREADS=1 DROP="143 159 452 857 838"
bash ../e396/dry_j4.sh _ej test orig short2
../../.venv5/bin/python -W ignore ../e396/list3.py _ej || exit 1
export ASK396=$PWD/../e396/ask3.json SKIP=_dv
../v89nb/other89.sh _ek ../e396/src396j4s.py "test orig short2" "think last_line precedent_q35_think precedent_last_line"
