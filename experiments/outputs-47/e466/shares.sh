#!/bin/bash
# E466: runs the programs of every finished answer file in the sandbox, one file after the other (8 workers each). Written with Claude.
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47; export OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= TAG=_v101; todo="A_header A_page A_middle B_page B_header"
while [ -n "$todo" ]; do
  left=""
  for x in $todo; do
    if [ "$(cat e466/raw_$x.jsonl 2> /dev/null | wc -l)" -ge 577 ]; then k=def; [[ $x == *page ]] && k=page; ../.venv5/bin/python -W ignore e430/shares430.py $k e466/raw_$x.jsonl e466/shares_$x.json > e466/shares_$x.log 2>&1; echo "$(date +%T) $x exit $? $(tail -1 e466/shares_$x.log | cut -c1-200)"; else left="$left $x"; fi
  done
  todo=$left; [ "$(date +%H%M)" -ge 1800 ] && { echo "gave up, left:$todo"; exit 1; }; [ -n "$todo" ] && sleep 5
done
