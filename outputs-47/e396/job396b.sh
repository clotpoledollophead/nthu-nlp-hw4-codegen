#!/bin/bash
# E396, second stage, only if rule 1 is passed (eval1.py): the slower look (first part: T without examples, second part: TP with 12 examples of the collection) for every close comparison of the tasks whose score can change and of the test's short descriptions. Usage: job396b.sh T|TP. Written with Claude.
N=02c6e1zzw1bzjhea_zb_qa99e_look396; until grep -q "gpuq: $N exit" run214.log; do sleep 3; done
export OPENBLAS_NUM_THREADS=1 DROP="143 159 452 857 838"; ../../.venv5/bin/python -W ignore ../e396/eval1.py _dy > ../e396/rule1.txt 2>&1 || { tail -n 1 ../e396/rule1.txt; echo "rule 1 is not passed: the second stage is not needed"; exit 0; }
export ASK396=$PWD/../e396/ask2.json
case $1 in T) ../v89nb/other89.sh _dw ../e396/src396s.py "test orig short2" "think last_line";; TP) ../v89nb/other89.sh _dv ../e396/src396s.py "test orig short2" "precedent_q35_think precedent_last_line";; esac
