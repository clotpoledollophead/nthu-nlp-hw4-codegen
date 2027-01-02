#!/bin/bash
# Re-run the offline vote simulation once all 5 E36 benchmarks have finished (DONE or FAIL).
ROOT=/home/S115065538/nthu-nlp-hw4-codegen
until [ $(grep -cE '(DONE|FAIL) (yi-coder-9b|opencoder-8b|qwen3-8b|nextcoder-7b|seed-coder-8b-t0.7)' $ROOT/outputs-21/status.log) -ge 5 ]; do sleep 60; done
cd $ROOT && HF_HOME=/workspace/hf_cache .venv5/bin/python outputs-25/vote25.py 2>&1 | grep -v -i warn > outputs-25/vote25-e36.log
echo "$(date -Is) VOTE25 E36 DONE" >> $ROOT/outputs-21/status.log
