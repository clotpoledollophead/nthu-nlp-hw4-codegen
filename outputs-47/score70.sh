#!/bin/bash
O=/home/S115065538/nthu-nlp-hw4-codegen/outputs-47; cd $O/..
export PATH=$PWD/.venv5/bin:$PATH
until grep -q "E152 c7b 10 seeds" $O/status.log; do sleep 30; done
python $O/e154score47.py 42 520 666 168 9487 5566 1314 888 9527 1337 > $O/score-e154.log 2>&1 && echo "$(date -Iseconds) DONE E154 score 10 seeds" >> $O/status.log || echo "$(date -Iseconds) FAIL E154 score" >> $O/status.log
