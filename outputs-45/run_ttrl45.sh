#!/bin/bash
# E96: test-time RL (majority-vote reward, no labels) on the 600 test + 131 offline tasks, two <=2B models.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O=$ROOT/outputs-45
export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
cd $ROOT
run() {  # gpu, name, model
  echo "$(date -Is) START E96 ttrl $2 (GPU $1)" >> $O/status.log
  CUDA_VISIBLE_DEVICES=$1 .venv5/bin/python $O/ttrl45.py --model $3 --out $O/ttrl-$2 > $O/ttrl-$2.log 2>&1 \
    && echo "$(date -Is) DONE E96 ttrl $2: $(grep EVAL $O/ttrl-$2.log | tail -1)" >> $O/status.log \
    || echo "$(date -Is) FAIL E96 ttrl $2" >> $O/status.log
}
run 0 vgrpo /workspace/hf_cache/models/acecoder-fsdp_agent-qwen_qwen2.5-coder-1.5b-instruct-grpo-69k-sys12-mtrl-d1fo-280-step &
run 1 yi 01-ai/Yi-Coder-1.5B-Chat &
wait
echo "$(date -Is) E96 END" >> $O/status.log
