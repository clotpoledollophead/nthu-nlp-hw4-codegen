#!/bin/bash
# E56: retrain the E30 GRPO adapters (same recipe, 8 epochs) after the E53 co-training runs; then score the trio.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O21=$ROOT/outputs-21; O28=$ROOT/outputs-28
export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
cd $ROOT
until grep -q "E53 co END" $O21/status.log && grep -q "E53 self END" $O21/status.log || grep -q "FAIL E53" $O21/status.log; do sleep 60; done
sleep 30
run() {  # gpu, name, model, extra
  echo "$(date -Is) START E56 grpo $2 (GPU $1)" >> $O21/status.log
  CUDA_VISIBLE_DEVICES=$1 .venv5/bin/python $O28/grpo28.py --model $3 --out $O28/grpo-$2 $4 > $O28/grpo-$2.log 2>&1 \
    && echo "$(date -Is) DONE E56 grpo $2: $(grep EVAL $O28/grpo-$2.log | tail -1)" >> $O21/status.log \
    || echo "$(date -Is) FAIL E56 grpo $2" >> $O21/status.log
}
( run 0 qwen Qwen/Qwen2.5-Coder-1.5B-Instruct ""; run 0 oc infly/OpenCoder-1.5B-Instruct --trust ) &
run 1 yi 01-ai/Yi-Coder-1.5B-Chat ""
wait
.venv5/bin/python $O28/trio_grpo28.py $O28/grpo-qwen $O28/grpo-yi $O28/grpo-oc > $O28/trio_grpo28.log 2>&1
echo "$(date -Is) E56 END" >> $O21/status.log
