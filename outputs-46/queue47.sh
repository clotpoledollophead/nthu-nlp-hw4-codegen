#!/bin/bash
# Queue 2 (2026-12-12): research-backed TTRL variants after queue46.
#   GPU 0 (after E100): gen Yi answers -> E101 co-training (VerlTool policy, Yi votes) -> E103 RESTRAIN-style weighting
#   GPU 1 (after E99) : E102 rank-1 LoRA, 10x lr (LoRA Without Regret) -> gen VerlTool answers -> E104 co-training (Yi policy, VerlTool votes)
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O45=$ROOT/outputs-45; O=$ROOT/outputs-46
export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
cd $ROOT
VG=/workspace/hf_cache/models/acecoder-fsdp_agent-qwen_qwen2.5-coder-1.5b-instruct-grpo-69k-sys12-mtrl-d1fo-280-step
YI=01-ai/Yi-Coder-1.5B-Chat
log() { echo "$(date -Is) $*" >> $O/status.log; }
run() {  # gpu, exp, name, model, extra
  log "START $2 $3 (GPU $1)"
  CUDA_VISIBLE_DEVICES=$1 .venv5/bin/python $O45/ttrl45.py --model $4 --epochs 2 --out $O45/ttrl-$3 $5 > $O45/ttrl-$3.log 2>&1 \
    && log "DONE $2 $3: $(grep -E 'EVAL|wrote' $O45/ttrl-$3.log | tail -1)" || log "FAIL $2 $3"
}
( until grep -q "E100 END" $O/status.log; do sleep 60; done
  run 0 GEN gen-yi $YI "--gen-only $O45/partner-yi.jsonl"
  run 0 E101 cotrain-vg $VG "--partner $O45/partner-yi.jsonl"
  run 0 E103 share $VG "--share-weight"
  log "Q47 GPU0 END" ) &
( until grep -q "E99 END" $O/status.log; do sleep 60; done
  run 1 E102 rank1 $VG "--rank 1 --lr 2e-4"
  run 1 GEN gen-vg $VG "--gen-only $O45/partner-vg.jsonl"
  run 1 E104 cotrain-yi $YI "--partner $O45/partner-vg.jsonl"
  log "Q47 GPU1 END" ) &
wait
log "QUEUE47 END"
