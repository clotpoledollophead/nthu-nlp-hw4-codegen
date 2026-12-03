#!/bin/bash
# E35: public fine-tunes of Qwen2.5-Coder-1.5B-Instruct (AceCoder GRPO by VerlTool; MBPP RFT LoRA by dmaheshwar22, merged), GPU 1.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; OUT=$ROOT/outputs-21; M=/workspace/hf_cache/models
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=1
JOBS=("verltool-acecoder-grpo-1.5b $M/acecoder-fsdp_agent-qwen_qwen2.5-coder-1.5b-instruct-grpo-69k-sys12-mtrl-d1fo-280-step"
      "qwen-1.5b-coder-sft-v1 $M/qwen-1.5b-coder-sft-v1-merged")
for job in "${JOBS[@]}"; do
  tag=${job%% *}
  echo "$(date -Is) START $tag" >> $OUT/status.log
  if python $OUT/bench21.py $job > $OUT/$tag.log 2>&1; then
    echo "$(date -Is) DONE $tag: $(tail -1 $OUT/$tag.log)" >> $OUT/status.log
  else
    echo "$(date -Is) FAIL $tag (see $tag.log)" >> $OUT/status.log
  fi
done
