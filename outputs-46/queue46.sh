#!/bin/bash
# Queue (2026-12-12): GPU 1 = E99 TTRL variants (minority protection); GPU 0 = E100 judge ablations after E98.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O45=$ROOT/outputs-45; O=$ROOT/outputs-46
export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
cd $ROOT
VG=/workspace/hf_cache/models/acecoder-fsdp_agent-qwen_qwen2.5-coder-1.5b-instruct-grpo-69k-sys12-mtrl-d1fo-280-step
log() { echo "$(date -Is) $*" >> $O/status.log; }

ttrl() {  # name, extra args  (GPU 1)
  log "START E99 ttrl-$1 (GPU 1)"
  CUDA_VISIBLE_DEVICES=1 .venv5/bin/python $O45/ttrl45.py --model $VG --epochs 2 --out $O45/ttrl-$1 $2 > $O45/ttrl-$1.log 2>&1 \
    && log "DONE E99 ttrl-$1: $(grep EVAL $O45/ttrl-$1.log | tail -1)" || log "FAIL E99 ttrl-$1"
}
judge() {  # tag, extra args  (GPU 0)
  log "START E100 judge-$1 (GPU 0)"
  CUDA_VISIBLE_DEVICES=0 .venv5/bin/python $O/judge46.py cv --batch 8 --tag $1 $2 > $O/judge46_cv_$1.log 2>&1 \
    && CUDA_VISIBLE_DEVICES=0 .venv5/bin/python $O/judge46.py select --tag $1 $2 > $O/judge46_select_$1.log 2>&1 \
    && log "DONE E100 judge-$1" || log "FAIL E100 judge-$1"
}

( ttrl strong "--min-agree 5"
  ttrl minority "--minority-reward 0.5"
  ttrl strong-minority "--min-agree 5 --minority-reward 0.5"
  log "E99 END" ) &

( until awk '/START E98/{f=0} /DONE E98|FAIL E98/{f=1} END{exit !f}' $O/status.log; do sleep 60; done
  judge 220m "--model /home/S115065538/.cache/huggingface/hub/models--Salesforce--codet5p-220m/snapshots/4c54f98fbb8ea3a54fda40ef98119a872c2f5aae"
  judge 770m-noout "--no-outputs"
  log "E100 END" ) &
wait
log "QUEUE46 END"
