#!/bin/bash
O=/home/S115065538/nthu-nlp-hw4-codegen/outputs-47; cd $O/..
export PATH=$PWD/.venv5/bin:$PATH
until grep -q "Q69 GPU0 END" $O/status.log && grep -q "DONE gen152 c7b seeds 168" $O/status.log; do sleep 30; done
python $O/e152score47.py c7b 42 520 666 168 9487 5566 1314 888 9527 1337 > $O/score-e152-c7b-10.log 2>&1 && echo "$(date -Iseconds) DONE E152 c7b 10 seeds: $(grep AVG $O/score-e152-c7b-10.log | grep -E ' 44f |Seed\+gr' | tr '\n' ';')" >> $O/status.log
