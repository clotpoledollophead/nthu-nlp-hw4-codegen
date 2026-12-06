#!/bin/bash
# E73 overnight: output-prediction variants on the 131 labelled tasks. Usage: run_night.sh <gpu> <after-marker>
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; OUT=$ROOT/outputs-30; M=/workspace/hf_cache/models
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1 \
       TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=$1
step() {  # step <log name> <command...>
  echo "$(date -Is) START $1 (GPU $GPU)" >> $OUT/status.log
  if "${@:2}" > $OUT/$1.log 2>&1; then echo "$(date -Is) DONE $1: $(tail -1 $OUT/$1.log)" >> $OUT/status.log
  else echo "$(date -Is) FAIL $1 (see outputs-30/$1.log)" >> $OUT/status.log; fi
}
GPU=$1
until grep -q "$2" $OUT/status.log; do sleep 30; done
if [ "$1" = 0 ]; then
  step pred-seed-s10 python $OUT/pred30.py seed-s10 $M/Seed-Coder-8B-Instruct --samples 9 --sample-seed 1
  step pred-seed-cot python $OUT/pred30.py seed-cot $M/Seed-Coder-8B-Instruct --cot --batch 8
  step pred-q35 python $OUT/pred30.py q35 Qwen/Qwen3.5-9B --think-off --batch 4
  step pred-glm4 python $OUT/pred30.py glm4 $M/GLM-4-9B-0414 --batch 4
  step pred-yi9 python $OUT/pred30.py yi9 $M/Yi-Coder-9B-Chat --batch 4
  step pred-q35-cot python $OUT/pred30.py q35-cot Qwen/Qwen3.5-9B --think-off --cot --batch 4
else
  step pred-c7-s10 python $OUT/pred30.py c7-s10 Qwen/Qwen2.5-Coder-7B-Instruct --samples 9 --sample-seed 1
  step pred-c7-cot python $OUT/pred30.py c7-cot Qwen/Qwen2.5-Coder-7B-Instruct --cot --batch 8
fi
echo "$(date -Is) NIGHT GPU $1 END" >> $OUT/status.log
