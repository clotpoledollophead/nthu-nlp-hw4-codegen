#!/bin/bash
# E35: VerlTool AceCoder-GRPO-1.5B on GPU 1 (restart after the queue was stopped).
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; OUT=$ROOT/outputs-21; M=/workspace/hf_cache/models
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=1
tag=verltool-acecoder-grpo-1.5b
echo "$(date -Is) START $tag (GPU 1, restart)" >> $OUT/status.log
if python $OUT/bench21.py $tag $M/acecoder-fsdp_agent-qwen_qwen2.5-coder-1.5b-instruct-grpo-69k-sys12-mtrl-d1fo-280-step > $OUT/$tag.log 2>&1; then
  echo "$(date -Is) DONE $tag: $(tail -1 $OUT/$tag.log)" >> $OUT/status.log
else
  echo "$(date -Is) FAIL $tag (see $tag.log)" >> $OUT/status.log
fi
