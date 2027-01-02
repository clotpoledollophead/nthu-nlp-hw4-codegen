#!/bin/bash
# E39: GLM-4-9B-0414 on the 131 tasks, two sampling settings in parallel, then the vote simulation with Seed-Coder.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; OUT=$ROOT/outputs-21
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false
run() {  # gpu tag args...
  local gpu=$1 tag=$2; shift 2
  echo "$(date -Is) START $tag (GPU $gpu)" >> $OUT/status.log
  if CUDA_VISIBLE_DEVICES=$gpu python $OUT/bench21.py $tag /workspace/hf_cache/models/GLM-4-9B-0414 --inference-only --batch 2 "$@" > $OUT/$tag.log 2>&1; then
    echo "$(date -Is) DONE $tag: $(tail -1 $OUT/$tag.log)" >> $OUT/status.log
  else echo "$(date -Is) FAIL $tag (see $tag.log)" >> $OUT/status.log; fi
}
run 0 glm-4-9b-t0.7 --temperature 0.7 --top-p 0.8 &
run 1 glm-4-9b &
wait
cd $ROOT && python outputs-25/vote25.py 2>&1 | grep -v -i warn > outputs-25/vote25-e39.log
echo "$(date -Is) VOTE25 E39 DONE" >> $OUT/status.log
