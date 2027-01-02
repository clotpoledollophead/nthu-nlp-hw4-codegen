#!/bin/bash
O=/home/S115065538/nthu-nlp-hw4-codegen/outputs-47; cd $O/..; export PATH=$PWD/.venv5/bin:$PATH
until grep -q "Q71 GPU0 END" $O/status.log && grep -q "Q71 GPU1 END" $O/status.log; do sleep 30; done
F=pred153_c7b.json; for f in pred157_c7b_seq.json pred157_c7b_n5.json pred153_sc2.json pred157_sc2_seq.json; do [ -f $O/$f ] && F=$F,$f; done
python $O/e157score47.py $F 42 520 666 168 9487 5566 1314 888 9527 1337 > $O/score-e157.log 2>&1 && echo "$(date -Iseconds) DONE E157 score" >> $O/status.log || echo "$(date -Iseconds) FAIL E157 score" >> $O/status.log
