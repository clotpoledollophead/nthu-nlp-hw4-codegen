#!/bin/bash
# E50: beam search (8 beams) for the <=2B models on the 131 tasks; runs after the Bolt no-thinking run on GPU 0.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; OUT=$ROOT/outputs-21; M=/workspace/hf_cache/models
export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=0 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
cd $ROOT
until grep -qE "(DONE|FAIL) bolt-e4b:|(DONE|FAIL) bolt-e4b \(" $OUT/status.log; do sleep 30; done
JOBS=("verltool-acecoder-grpo-1.5b|.venv5|$M/acecoder-fsdp_agent-qwen_qwen2.5-coder-1.5b-instruct-grpo-69k-sys12-mtrl-d1fo-280-step"
      "qwen2.5-coder-1.5b|.venv5|Qwen/Qwen2.5-Coder-1.5B-Instruct"
      "qwen-1.5b-coder-sft-v1|.venv5|$M/qwen-1.5b-coder-sft-v1-merged"
      "yi-coder-1.5b|.venv|01-ai/Yi-Coder-1.5B-Chat"
      "opencoder-1.5b|.venv|infly/OpenCoder-1.5B-Instruct")
for j in "${JOBS[@]}"; do
  IFS='|' read tag venv hub <<< "$j"; t=$tag-beam8
  echo "$(date -Is) START $t (GPU 0)" >> $OUT/status.log
  if $ROOT/$venv/bin/python $OUT/bench21.py $t $hub --beams 8 --batch 4 > $OUT/$t.log 2>&1; then
    echo "$(date -Is) DONE $t: $(tail -1 $OUT/$t.log)" >> $OUT/status.log
  else
    echo "$(date -Is) FAIL $t (see $t.log)" >> $OUT/status.log
  fi
done
.venv5/bin/python $OUT/beamscore21.py verltool-acecoder-grpo-1.5b qwen2.5-coder-1.5b qwen-1.5b-coder-sft-v1 yi-coder-1.5b opencoder-1.5b > $OUT/beamscore21.log 2>&1
echo "$(date -Is) E50 BEAM END" >> $OUT/status.log
