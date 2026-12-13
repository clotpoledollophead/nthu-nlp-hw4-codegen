#!/bin/bash
# Queue 51, GPU 1 (2026-12-13), starts when queue49's GPU 1 lane ends. Aim: something that adds to V21.
# E119: distil V21's votes into a <=2B model (the E104 recipe with V21 = Seed-Coder-8B + Coder-7B as the fixed
#   partner instead of VerlTool; co-training, Blum & Mitchell 1998; pseudo-label self-training, Noisy Student,
#   Xie et al. 2020). V21's 18 fixed answers vote at weight 0.5 (= 9 votes vs the policy's 8). Then the student
#   joins V21 as a third voter (w 1/0.5/0.25/tie-break), scored on 2 sampling seeds that are not the ones it learnt from.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O45=$ROOT/outputs-45; O=$ROOT/outputs-46
export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=1
cd $ROOT
VG=/workspace/hf_cache/models/acecoder-fsdp_agent-qwen_qwen2.5-coder-1.5b-instruct-grpo-69k-sys12-mtrl-d1fo-280-step
YI=01-ai/Yi-Coder-1.5B-Chat
log() { echo "$(date -Is) $*" >> $O/status.log; }
until grep -q "Q49 GPU1 END\|FAIL E115\|DONE E115" $O/status.log; do sleep 60; done
run() {
  log "START $1 $2 (GPU 1)"
  .venv5/bin/python $O45/ttrl45.py --model $3 --out $O45/ttrl-$2 $4 > $O45/ttrl-$2.log 2>&1 \
    && log "DONE $1 $2: $(grep -E 'EVAL|wrote' $O45/ttrl-$2.log | tail -1)" || log "FAIL $1 $2"
}
seedeval() {
  for s in 11 12; do
    log "START E119 seed $1 $s (GPU 1)"
    .venv5/bin/python $O45/ttrl45.py --model $2 --out $O45/seed-$1 --load-adapter $3 --eval-only seed$s --sample-seed $s \
      > $O45/seed-$1-s$s.log 2>&1 && log "DONE E119 seed $1 $s: $(grep EVAL $O45/seed-$1-s$s.log | tail -1)" || log "FAIL E119 seed $1 $s"
  done
}
run E119a v21student-vg $VG "--epochs 2 --partner $O45/partner-v21.jsonl --partner-weight 0.5"
run E119b v21student-yi $YI "--epochs 2 --partner $O45/partner-v21.jsonl --partner-weight 0.5"
seedeval v21s-vg2 $VG $O45/ttrl-v21student-vg/adapter-epoch2
seedeval v21s-yi2 $YI $O45/ttrl-v21student-yi/adapter-epoch2
seedeval v21s-vg1 $VG $O45/ttrl-v21student-vg/adapter-epoch1
seedeval v21s-yi1 $YI $O45/ttrl-v21student-yi/adapter-epoch1
log "START E119 score"
cd $O45 && $ROOT/.venv5/bin/python $O/v21student46.py v21s-vg1 v21s-vg2 v21s-yi1 v21s-yi2 2>&1 | grep -v Loaded > $O/v21student46.log \
  && log "DONE E119 score: $(grep AVG $O/v21student46.log | tr '\n' ';' | cut -c1-400)" || log "FAIL E119 score"
log "Q51 GPU1 END"
