#!/bin/bash
# Queue 4 (started 2026-12-13 13:0x; was meant to run overnight but was not launched). All variants on top of
# E99 strong (--min-agree 5), VerlTool-GRPO-1.5B, 2 epochs unless noted.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O45=$ROOT/outputs-45; O=$ROOT/outputs-46
export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
cd $ROOT
VG=/workspace/hf_cache/models/acecoder-fsdp_agent-qwen_qwen2.5-coder-1.5b-instruct-grpo-69k-sys12-mtrl-d1fo-280-step
YI=01-ai/Yi-Coder-1.5B-Chat
log() { echo "$(date -Is) $*" >> $O/status.log; }
run() {  # gpu, exp, name, model, extra
  log "START $2 $3 (GPU $1)"
  CUDA_VISIBLE_DEVICES=$1 .venv5/bin/python $O45/ttrl45.py --model $4 --out $O45/ttrl-$3 $5 > $O45/ttrl-$3.log 2>&1 \
    && log "DONE $2 $3: $(grep -E 'EVAL|wrote' $O45/ttrl-$3.log | tail -1)" || log "FAIL $2 $3"
}
( run 0 SUB gen-vg-strong2 $VG "--load-adapter $O45/ttrl-strong/adapter-epoch2 --gen-only $O45/test-vg-strong2.jsonl"
  run 0 SUB gen-vg-cotrain1 $VG "--load-adapter $O45/ttrl-cotrain-vg/adapter-epoch1 --gen-only $O45/test-vg-cotrain1.jsonl"
  run 0 E109a strong-fkl $VG "--epochs 2 --min-agree 5 --kl-coef 0.04 --kl-type forward"
  run 0 E111 strong-unlikely $VG "--epochs 2 --min-agree 5 --objective unlikely"
  run 0 E113 strong-harmony $VG "--epochs 2 --min-agree 5 --harmony"
  run 0 E114 strong-seed2 $VG "--epochs 2 --min-agree 5 --seed 2"
  log "Q49 GPU0 END" ) &
( run 1 E109b strong-js $VG "--epochs 2 --min-agree 5 --kl-coef 0.04 --kl-type js --micro 2"
  run 1 E110 strong-lowlr $VG "--epochs 3 --min-agree 5 --lr 1e-5"
  run 1 E112 strong-passk $VG "--epochs 2 --min-agree 5 --objective passk"
  run 1 E114 strong-seed3 $VG "--epochs 2 --min-agree 5 --seed 3"
  run 1 E115 yi-strong $YI "--epochs 2 --min-agree 5"
  log "Q49 GPU1 END" ) &
wait
log "QUEUE49 END"
