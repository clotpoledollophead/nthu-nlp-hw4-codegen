#!/bin/bash
# Qwen3 part of the V61 notebook smoke test, after V65, P65, V64, V66 and V69 have released the GPUs
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v61nb
until grep -qE '^[0-9]{2}-[0-9]{2} [0-9:]{5} V64 done' ../status.log && grep -qE '^[0-9]{2}-[0-9]{2} [0-9:]{5} V69 (done|FAILED)' ../status.log; do sleep 60; done
../../.venv5/bin/python smoke61.py gpu > smoke_gpu.log 2>&1
echo "$(date '+%m-%d %H:%M') NB61 smoke done: $(tail -1 smoke_gpu.log | cut -c1-200)" >> ../status.log
