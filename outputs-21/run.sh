#!/bin/bash
# E29: benchmark frozen <2B code models. Usage: run.sh <gpu> ; each GPU runs its own queue.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; OUT=$ROOT/outputs-21
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=$1
LOCAL=$HOME/.cache/huggingface/hub
if [ "$1" = 0 ]; then
  JOBS=("qwen2.5-coder-1.5b Qwen/Qwen2.5-Coder-1.5B-Instruct"
        "maincoder-1b Maincode/Maincoder-1B --trust --cache $LOCAL"
        "deepseek-coder-1.3b deepseek-ai/deepseek-coder-1.3b-instruct --cache $LOCAL"
        "qwen3.5-0.8b Qwen/Qwen3.5-0.8B --think-off")
else
  JOBS=("qwen3.5-2b Qwen/Qwen3.5-2B --think-off"
        "opencoder-1.5b infly/OpenCoder-1.5B-Instruct"
        "yi-coder-1.5b 01-ai/Yi-Coder-1.5B-Chat")
fi
for job in "${JOBS[@]}"; do
  tag=${job%% *}
  echo "$(date -Is) START $tag" >> $OUT/status.log
  if python $OUT/bench21.py $job > $OUT/$tag.log 2>&1; then
    echo "$(date -Is) DONE $tag: $(tail -1 $OUT/$tag.log)" >> $OUT/status.log
  else
    echo "$(date -Is) FAIL $tag (see $tag.log)" >> $OUT/status.log
  fi
done
