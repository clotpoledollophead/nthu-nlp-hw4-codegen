#!/bin/bash
# E31: after the E30 Yi/OpenCoder runs finish, smoke-test then run pass@k (GPU0) and unlikeliness (GPU1)
# on Qwen2.5-Coder-1.5B with E30's settings otherwise.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; D=$ROOT/outputs-22
until [ $(grep -cE '(DONE|FAIL) (yi|opencoder)' $D/status.log) -ge 2 ]; do sleep 30; done
export PATH=$ROOT/.venv/bin:$PATH HF_HOME=/workspace/hf_cache TOKENIZERS_PARALLELISM=false
for obj in passk unlikely; do
  CUDA_VISIBLE_DEVICES=0 python $D/grpo22.py --objective $obj --limit 4 --epochs 1 --eval-every 1 \
     --out /tmp/claude-1037/-home-S115065538/c92d356e-a322-4683-b11f-d4185e437cef/scratchpad/smoke-$obj \
     > $D/smoke-$obj.log 2>&1 || { echo "$(date -Is) FAIL smoke $obj" >> $D/status.log; exit 1; }
  echo "$(date -Is) SMOKE OK $obj" >> $D/status.log
done
bash $D/run.sh 0 qwen-coder-1.5b-passk Qwen/Qwen2.5-Coder-1.5B-Instruct --objective passk --k 4 &
bash $D/run.sh 1 qwen-coder-1.5b-unlikely Qwen/Qwen2.5-Coder-1.5B-Instruct --objective unlikely --beta-rank 0.25 &
wait
