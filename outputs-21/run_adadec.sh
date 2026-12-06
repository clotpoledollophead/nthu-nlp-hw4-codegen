#!/bin/bash
# E51: simplified AdaDec (entropy-triggered lookahead) for the Qwen-based 1.5B models, after the E50 beam runs on GPU 0.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; OUT=$ROOT/outputs-21; M=/workspace/hf_cache/models
export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=0
cd $ROOT
until grep -q "E50 BEAM END" $OUT/status.log; do sleep 30; done
for j in "verltool-acecoder-grpo-1.5b|$M/acecoder-fsdp_agent-qwen_qwen2.5-coder-1.5b-instruct-grpo-69k-sys12-mtrl-d1fo-280-step" \
         "qwen2.5-coder-1.5b|Qwen/Qwen2.5-Coder-1.5B-Instruct" "qwen-1.5b-coder-sft-v1|$M/qwen-1.5b-coder-sft-v1-merged"; do
  tag=${j%%|*}; hub=${j#*|}
  echo "$(date -Is) START $tag-adadec (GPU 0)" >> $OUT/status.log
  if $ROOT/.venv5/bin/python $OUT/adadec21.py $tag $hub > $OUT/$tag-adadec.log 2>&1; then
    echo "$(date -Is) DONE $tag-adadec" >> $OUT/status.log
  else
    echo "$(date -Is) FAIL $tag-adadec (see $tag-adadec.log)" >> $OUT/status.log
  fi
done
echo "$(date -Is) E51 ADADEC END" >> $OUT/status.log
