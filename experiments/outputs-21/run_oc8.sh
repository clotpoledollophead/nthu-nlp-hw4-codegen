#!/bin/bash
# E37: OpenCoder-8B again with --trust (its tokenizer needs custom code), then re-run the vote simulation.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; OUT=$ROOT/outputs-21
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=1
tag=opencoder-8b
echo "$(date -Is) START $tag (GPU 1, --trust)" >> $OUT/status.log
if python $OUT/bench21.py $tag /workspace/hf_cache/models/OpenCoder-8B-Instruct --inference-only --batch 2 --trust > $OUT/$tag.log 2>&1; then
  echo "$(date -Is) DONE $tag: $(tail -1 $OUT/$tag.log)" >> $OUT/status.log
else
  echo "$(date -Is) FAIL $tag (see $tag.log)" >> $OUT/status.log
fi
cd $ROOT && python outputs-25/vote25.py 2>&1 | grep -v -i warn > outputs-25/vote25-e37.log
echo "$(date -Is) VOTE25 E37 DONE" >> $OUT/status.log
