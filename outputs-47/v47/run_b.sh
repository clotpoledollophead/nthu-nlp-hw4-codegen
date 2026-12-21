#!/bin/bash
# V47 GPU1: 7B seed 2026
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v47
export CUDA_VISIBLE_DEVICES=1
../../.venv5/bin/python gen47.py step2 s2_2026.jsonl --seed 2026 > s2_2026.log 2>&1
echo "$(date '+%m-%d %H:%M') V47 7B s2026 done" >> ../status.log
