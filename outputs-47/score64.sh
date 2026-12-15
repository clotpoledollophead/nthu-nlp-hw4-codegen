#!/bin/bash
O=/home/S115065538/nthu-nlp-hw4-codegen/outputs-47
export PATH=/home/S115065538/nthu-nlp-hw4-codegen/.venv5/bin:$PATH
for X in ox k2; do
  M=$X; [ $X = k2 ] && M=k2-low
  ( until grep -q "Q64 $M seeds END" $O/status.log; do sleep 60; done
    echo "$(date -Is) START E145 score $X" >> $O/status.log
    cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-45 && python $O/e145score47.py $X 42 520 666 168 9487 5566 1314 888 9527 1337 > $O/score-e145-$X.log 2>&1
    echo "$(date -Is) DONE E145 score $X: $(grep AVG $O/score-e145-$X.log | tr '\n' ';')" >> $O/status.log ) &
done
wait
