#!/bin/bash
# Queue 5, GPU 0 (2026-12-13), replaces queue49's GPU 0 lane after the E105 seed check.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O45=$ROOT/outputs-45; O=$ROOT/outputs-46
export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=0
cd $ROOT
VG=/workspace/hf_cache/models/acecoder-fsdp_agent-qwen_qwen2.5-coder-1.5b-instruct-grpo-69k-sys12-mtrl-d1fo-280-step
YI=01-ai/Yi-Coder-1.5B-Chat
log() { echo "$(date -Is) $*" >> $O/status.log; }
run() {  # exp, name, model, extra
  log "START $1 $2 (GPU 0)"
  .venv5/bin/python $O45/ttrl45.py --model $3 --out $O45/ttrl-$2 $4 > $O45/ttrl-$2.log 2>&1 \
    && log "DONE $1 $2: $(grep -E 'EVAL|wrote' $O45/ttrl-$2.log | tail -1)" || log "FAIL $1 $2"
}
seedeval() {  # name, model, adapter
  for s in 11 12; do
    log "START E105b $1 seed $s (GPU 0)"
    .venv5/bin/python $O45/ttrl45.py --model $2 --out $O45/seed-$1 --load-adapter $3 --eval-only seed$s --sample-seed $s \
      > $O45/seed-$1-s$s.log 2>&1 && log "DONE E105b $1 seed $s: $(grep EVAL $O45/seed-$1-s$s.log | tail -1)" || log "FAIL E105b $1 seed $s"
  done
}
# 1. Is E104 (Yi co-trained with VerlTool votes) real? Two fresh sampling seeds per checkpoint.
seedeval yi-cotrain1 $YI $O45/ttrl-cotrain-yi/adapter-epoch1
seedeval yi-cotrain2 $YI $O45/ttrl-cotrain-yi/adapter-epoch2
# 2. Test-set answers (all 731 tasks) for the submission candidates.
run SUB gen-yi-cotrain2 $YI "--load-adapter $O45/ttrl-cotrain-yi/adapter-epoch2 --gen-only $O45/test-yi-cotrain2.jsonl"
run SUB gen-yi-cotrain1 $YI "--load-adapter $O45/ttrl-cotrain-yi/adapter-epoch1 --gen-only $O45/test-yi-cotrain1.jsonl"
run SUB gen-vg-cotrain1 $VG "--load-adapter $O45/ttrl-cotrain-vg/adapter-epoch1 --gen-only $O45/test-vg-cotrain1.jsonl"
log "START SUB csv"
.venv5/bin/python $O/sub46.py $O/submission-vgbase-yicot1.csv $O45/partner-vg.jsonl $O45/test-yi-cotrain1.jsonl >> $O/sub46.log 2>&1
.venv5/bin/python $O/sub46.py $O/submission-vgcot1-yicot2.csv $O45/test-vg-cotrain1.jsonl $O45/test-yi-cotrain2.jsonl >> $O/sub46.log 2>&1
.venv5/bin/python $O/sub46.py $O/submission-vgbase-yibase.csv $O45/partner-vg.jsonl $O45/partner-yi.jsonl >> $O/sub46.log 2>&1
log "DONE SUB csv: $(tail -3 $O/sub46.log | cut -c1-80 | tr '\n' ' ')"
# 3. E116/E117: second round of co-training (Blum & Mitchell 1998): VerlTool learns from the improved Yi's votes,
#    then Yi (from its start) learns from that improved VerlTool's votes.
run E116 cotrain2-vg $VG "--epochs 2 --partner $O45/test-yi-cotrain2.jsonl"
run SUB gen-vg-cotrain2r1 $VG "--load-adapter $O45/ttrl-cotrain2-vg/adapter-epoch1 --gen-only $O45/test-vg-cotrain2r1.jsonl"
run E117 cotrain2-yi $YI "--epochs 2 --partner $O45/test-vg-cotrain2r1.jsonl"
# 4. The rest of queue49's GPU 0 lane.
run E109a strong-fkl $VG "--epochs 2 --min-agree 5 --kl-coef 0.04 --kl-type forward"
run E111 strong-unlikely $VG "--epochs 2 --min-agree 5 --objective unlikely"
run E113 strong-harmony $VG "--epochs 2 --min-agree 5 --harmony"
run E114 strong-seed2 $VG "--epochs 2 --min-agree 5 --seed 2"
log "Q50 GPU0 END"
