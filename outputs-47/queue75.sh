#!/bin/bash
# E161: Coder-7B-Instruct pool with the base model's predicted asserts in the prompt (pred157_c7b_seq.json), GPU 0
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O21=$ROOT/outputs-21; O=$ROOT/outputs-47
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=0
cd $ROOT
log() { echo "$(date -Is) $*" >> $O/status.log; }
for s in "$@"; do
  log "START E161 c7pa seed $s"
  python $O21/bench21.py e161-c7pa-s$s Qwen/Qwen2.5-Coder-7B-Instruct --inference-only --batch 4 --test --sample-seed $s \
    --pred-asserts $O/pred157_c7b_seq.json > $O21/e161-c7pa-s$s.log 2>&1 && log "DONE E161 c7pa seed $s" || log "FAIL E161 c7pa seed $s"
done
log "Q75 END"
