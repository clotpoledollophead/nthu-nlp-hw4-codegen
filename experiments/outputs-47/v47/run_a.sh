#!/bin/bash
# V47 GPU0: step 1 SFT -> 1.5B candidates -> 7B seed 2027
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v47
PY=../../.venv5/bin/python
export CUDA_VISIBLE_DEVICES=0
echo "$(date '+%m-%d %H:%M') V47 A start" >> ../status.log
[ -f sft/best/adapter_config.json ] || $PY sft47.py sft > sft.log 2>&1
$PY gen47.py step1 s1.jsonl --seed 2026 --adapter sft/best > s1.log 2>&1
echo "$(date '+%m-%d %H:%M') V47 step1 done" >> ../status.log
$PY gen47.py step2 s2_2027.jsonl --seed 2027 > s2_2027.log 2>&1
echo "$(date '+%m-%d %H:%M') V47 7B s2027 done" >> ../status.log
