#!/bin/bash
O=/home/S115065538/nthu-nlp-hw4-codegen/outputs-47; cd $O/..; export PATH=$PWD/.venv5/bin:$PATH
until grep -q "Q72 GPU1 END" $O/status.log && grep -q "Q72 GPU0 END" $O/status.log; do sleep 30; done
F=pred153_c7b.json; for f in pred157_c7b_n5.json pred159_c7b_harness.json pred153_dsb.json pred159_dsb_harness.json; do [ -f $O/$f ] && F=$F,$f; done
python $O/e157score47.py $F 42 520 666 168 9487 5566 1314 888 9527 1337 > $O/score-e159.log 2>&1 && echo "$(date -Iseconds) DONE E159 score" >> $O/status.log || echo "$(date -Iseconds) FAIL E159 score" >> $O/status.log
