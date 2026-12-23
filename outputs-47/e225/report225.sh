#!/bin/bash
cd "$(dirname "$0")"; until grep -q "gpuq: 02f_twil_orig exit" ../e214/run214.log; do sleep 3; done; grep "gpuq: 02f_twil_orig exit" ../e214/run214.log; ../../.venv5/bin/python eval225.py 2>&1 | grep -v "^Loaded\|^Reworded\|fixes match"
