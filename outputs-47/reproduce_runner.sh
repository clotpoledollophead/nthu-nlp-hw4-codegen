#!/usr/bin/env bash
set -u
ROOT=/home/S115065538/nthu-nlp-hw4-codegen
O=$ROOT/outputs-47
O21=$ROOT/outputs-21
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 \
  TOKENIZERS_PARALLELISM=false PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True

log() { echo "$(date -Is) $*" >> "$O/status.log"; }
log "REPRO START: executing available REPRODUCE.md stages before Q91"

# Step 1: available SFT implementation.  sft24 uses the same data split and
# LoRA trainer; its target list is broader than the document's q/v-only list.
export CUDA_VISIBLE_DEVICES=0
log "REPRO STEP1 START qwen15 lora r8 lr5e-5 batch2 epochs5"
cd "$ROOT"
python outputs-24/sft24.py ref \
  --model Qwen/Qwen2.5-Coder-1.5B-Instruct \
  --epochs 5 --lr 5e-5 --rank 8 --batch 2 \
  --out outputs-47/repro-step1 \
  > "$O/repro-step1.log" 2>&1 \
  && log "REPRO STEP1 DONE" || log "REPRO STEP1 FAIL (see repro-step1.log)"

# Step 2: closest available 7B inference.  bench21 has fixed V21 shots and
# sampling; retrieval-specific Jaccard shots/call-list prompting are not
# implemented in this checkout, so this is recorded as an approximation.
export CUDA_VISIBLE_DEVICES=1
log "REPRO STEP2 START qwen7 approximate 3-shot seeds2026/2027 test"
cd "$O21"
for seed in 2026 2027; do
  tag="repro-step2-c7-s$seed"
  python bench21.py "$tag" Qwen/Qwen2.5-Coder-7B-Instruct \
    --inference-only --test --n-shots 3 --shot-seed "$seed" \
    --sample-seed "$seed" --temperature 0.8 --top-p 0.95 --max-new 512 \
    > "$O/$tag.log" 2>&1 \
    && log "REPRO STEP2 DONE $tag" || log "REPRO STEP2 FAIL $tag"
done

log "REPRO STEP3 SKIP: requires candidate-selection/voting glue not present as a runnable script"
log "REPRO STEP4 SKIP: Qwen3-8B revision b968826/FP8 checkpoint is not available locally"
log "REPRO END"
