#!/bin/bash
ROOT=/home/S115065538/nthu-nlp-hw4-codegen
until [ $(grep -c 'E41 QUEUE . END' $ROOT/outputs-21/status.log) -ge 2 ]; do sleep 60; done
cd $ROOT && .venv5/bin/python outputs-25/vote25.py 2>&1 | grep -v -i warn > outputs-25/vote25-e41.log
echo "$(date -Is) VOTE25 E41 DONE" >> $ROOT/outputs-21/status.log
