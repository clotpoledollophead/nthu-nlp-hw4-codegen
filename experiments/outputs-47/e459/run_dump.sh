#!/bin/bash
# The dumps for E459, three task sets at the same time (about a minute each). Usage: run_dump.sh first|new. Written with Claude.
cd "$(dirname "$0")/../v89nb"; export OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=; O=/home/S115065538/nthu-nlp-hw4-codegen/outputs-47
[ "$1" = first ] && export SRC=../e448/src448.py TAG=_d459 NEW_RIVALS=$O/e448/new448.json || export SRC=../e455/src455.py TAG=_e459 NEW_RIVALS=$O/e455/new455a.json
for m in orig short2 test; do ../../.venv5/bin/python -W ignore ../e459/dump459.py $m $1 > ../e459/dump_${m}_$1.log 2>&1 & done; wait; tail -qn 1 ../e459/dump_*_$1.log
