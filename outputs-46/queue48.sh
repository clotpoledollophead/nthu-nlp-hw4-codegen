#!/bin/bash
# Queue 3 (2026-12-12 evening).
#   GPU 0 (now)       : E105 seed check of the leading checkpoints -> E106 strong + co-training -> E108 strong + KL
#   GPU 1 (after E104): E107 strong + entropy bonus
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O45=$ROOT/outputs-45; O=$ROOT/outputs-46
export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
cd $ROOT
VG=/workspace/hf_cache/models/acecoder-fsdp_agent-qwen_qwen2.5-coder-1.5b-instruct-grpo-69k-sys12-mtrl-d1fo-280-step
YI=01-ai/Yi-Coder-1.5B-Chat
log() { echo "$(date -Is) $*" >> $O/status.log; }
run() {  # gpu, exp, name, model, extra
  log "START $2 $3 (GPU $1)"
  CUDA_VISIBLE_DEVICES=$1 .venv5/bin/python $O45/ttrl45.py --model $4 --epochs 2 --out $O45/ttrl-$3 $5 > $O45/ttrl-$3.log 2>&1 \
    && log "DONE $2 $3: $(grep -E 'EVAL' $O45/ttrl-$3.log | tail -1)" || log "FAIL $2 $3"
}
seedeval() {  # name, model, adapter-or-empty
  for s in 11 12; do
    log "START E105 $1 seed $s (GPU 0)"
    CUDA_VISIBLE_DEVICES=0 .venv5/bin/python $O45/ttrl45.py --model $2 --out $O45/seed-$1 ${3:+--load-adapter $3} \
      --eval-only seed$s --sample-seed $s > $O45/seed-$1-s$s.log 2>&1 \
      && log "DONE E105 $1 seed $s: $(grep EVAL $O45/seed-$1-s$s.log | tail -1)" || log "FAIL E105 $1 seed $s"
  done
}
( seedeval vg-base $VG ""
  seedeval yi-base $YI ""
  seedeval vg-strong2 $VG $O45/ttrl-strong/adapter-epoch2
  seedeval vg-cotrain1 $VG $O45/ttrl-cotrain-vg/adapter-epoch1
  log "E105 END"
  run 0 E106 strong-cotrain $VG "--min-agree 9 --partner $O45/partner-yi.jsonl"
  run 0 E108 strong-kl $VG "--min-agree 5 --kl-coef 0.04"
  log "Q48 GPU0 END" ) &
( until grep -q "Q47 GPU1 END" $O/status.log; do sleep 60; done
  run 1 E107 strong-entropy $VG "--min-agree 5 --entropy-coef 0.01"
  log "Q48 GPU1 END" ) &
wait
log "QUEUE48 END"
