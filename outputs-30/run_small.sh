#!/bin/bash
# E71 (LoRA rank sweep) and E72 (small-model temperature sweep), after the E69/E70 jobs. Usage: run_small.sh <gpu>
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O21=$ROOT/outputs-21; OUT=$ROOT/outputs-30; M=/workspace/hf_cache/models
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1 \
       TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=$1
GRPO=$M/acecoder-fsdp_agent-qwen_qwen2.5-coder-1.5b-instruct-grpo-69k-sys12-mtrl-d1fo-280-step
step() {  # step <log name> <command...>
  echo "$(date -Is) START $1 (GPU $GPU)" >> $OUT/status.log
  if "${@:2}" > $OUT/$1.log 2>&1; then echo "$(date -Is) DONE $1: $(tail -1 $OUT/$1.log)" >> $OUT/status.log
  else echo "$(date -Is) FAIL $1 (see outputs-30/$1.log)" >> $OUT/status.log; fi
}
temps() {  # temps <tag> <hub>
  for t in 0.2 0.4 0.6 0.8 1.0 1.2; do for s in 0 1; do
    [ "$t" = 1.0 ] && [ "$s" = 0 ] && continue  # the existing default-seed set is the T=1.0 first set
    step $1-T$t-s$s python $O21/bench21.py $1-T$t-s$s $2 --temperature $t --sample-seed $s
  done; done
}
GPU=$1
until grep -q "AFTER GPU $1 END" $OUT/status.log; do sleep 30; done
if [ "$1" = 1 ]; then
  for r in 1 2 4 8 16 32 64 128 256; do
    tg=rank30-r$r-q15
    step $tg.train python $OUT/rank30.py train --rank $r
    if [ -f $M/rank30/r$r-q15-1.5b/model.safetensors ]; then
      step $tg python $O21/bench21.py $tg $M/rank30/r$r-q15-1.5b
      step $tg-s1 python $O21/bench21.py $tg-s1 $M/rank30/r$r-q15-1.5b --sample-seed 1
    fi
  done
  for r in 4 64 256; do
    tg=rank30-r$r-rs-q15
    step $tg.train python $OUT/rank30.py train --rank $r --rslora
    if [ -f $M/rank30/r$r-rs-q15-1.5b/model.safetensors ]; then
      step $tg python $O21/bench21.py $tg $M/rank30/r$r-rs-q15-1.5b
      step $tg-s1 python $O21/bench21.py $tg-s1 $M/rank30/r$r-rs-q15-1.5b --sample-seed 1
    fi
  done
else
  temps qwen2.5-coder-1.5b Qwen/Qwen2.5-Coder-1.5B-Instruct
  temps verltool-acecoder-grpo-1.5b $GRPO
  temps yi-coder-1.5b 01-ai/Yi-Coder-1.5B-Chat
fi
echo "$(date -Is) SMALL GPU $1 END" >> $OUT/status.log
