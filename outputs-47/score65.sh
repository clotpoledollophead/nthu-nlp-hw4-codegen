#!/bin/bash
O=/home/S115065538/nthu-nlp-hw4-codegen/outputs-47
until [ $(grep -c "Q65 GPU. END" $O/status.log) -ge 2 ]; do sleep 60; done
export PATH=/home/S115065538/nthu-nlp-hw4-codegen/.venv5/bin:$PATH
echo "$(date -Is) START E146 score" >> $O/status.log
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-45 && python $O/e146score47.py 42 520 666 > $O/score-e146.log 2>&1
echo "$(date -Is) DONE E146 score: $(grep AVG $O/score-e146.log | tr '\n' ';')" >> $O/status.log
