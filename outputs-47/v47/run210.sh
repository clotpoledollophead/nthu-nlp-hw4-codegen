#!/bin/bash
# E210: TwIL-8B and VibeThinker-3B (thinking, 4 answers) on the 134 labelled tasks and 128 vague titles, after E209 has left the GPUs. Rule fixed before the run,
# see EXPERIMENTS.md. Only waits for my own E209 session; starts nothing while a GPU is in use. Written with Claude.
cd "$(dirname "$0")" || exit 1; D=../e210; VP=../../.venv-vllm/bin/python; PY=../../.venv5/bin/python; export HF_HUB_OFFLINE=1
say() { echo "$(date '+%m-%d %H:%M') $*" | tee -a $D/run210.log ../status.log; }
say "run210: waiting for the downloads and for E209"
until [ "$(grep -c '^exit' $D/download.log)" -ge 2 ]; do sleep 3; done; grep -q "^exit vibe 0" $D/download.log && grep -q "^exit twil 0" $D/download.log || { say "run210: a download failed"; exit 1; }
while tmux has-session -t e209 2> /dev/null; do sleep 3; done
one() { # GPU, model, options
  until [ "$(nvidia-smi -i $1 --query-gpu=memory.used --format=csv,noheader,nounits)" -lt 1000 ]; do sleep 3; done; say "run210: $2 starts on GPU $1"
  CUDA_VISIBLE_DEVICES=$1 $VP q84.py $D/in.jsonl $D/$2.jsonl --model $2 $3 > $D/$2.log 2>&1; say "run210: $2 exit $?, $(wc -l < $D/$2.jsonl) of $(wc -l < $D/in.jsonl) prompts | $(tail -1 $D/$2.log | cut -c1-120)"
  CUDA_VISIBLE_DEVICES="" $PY clause82.py eval $D/$2.jsonl $D/$2.json > $D/$2_eval.log 2>&1; CUDA_VISIBLE_DEVICES="" $PY eval84.py $D/$2.json > $D/$2_result.txt 2>&1; say "run210: $2 scored | $(head -1 $D/$2_result.txt)"; }
one 1 twil "--think 8192" & ( while tmux has-session -t v85 2> /dev/null; do sleep 3; done; one 0 vibe "--think 16384" ) & wait; say "run210: all done"  # GPU 0 only after V85
