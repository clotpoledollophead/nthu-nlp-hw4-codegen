#!/bin/bash
ROOT=/home/S115065538/nthu-nlp-hw4-codegen
until [ $(grep -c 'E40 QUEUE . END' $ROOT/outputs-21/status.log) -ge 2 ]; do sleep 60; done
cd $ROOT && .venv5/bin/python outputs-25/prompt40.py 2>&1 | grep -v -iE 'warn|^Loaded' > outputs-25/prompt40.log
echo "$(date -Is) PROMPT40 DONE" >> $ROOT/outputs-21/status.log
