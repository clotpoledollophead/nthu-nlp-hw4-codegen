#!/bin/bash
# 12-21: the 5-shot step-2 check OOM-ed at batch 2 inside chain38; rerun at batch 1 after chain38 (resumable).
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O=$ROOT/outputs-47; D=$O/v31; E=$O/v38
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
log() { echo "$(date -Is) $*" >> $O/status.log; }
cd $O
until grep -qE "^[0-9T:+-]+ CHAIN38 DONE$" status.log; do sleep 120; done
log "K5B START 5-shot rerun at batch 1"
for k in 0 1; do
  CUDA_VISIBLE_DEVICES=$k python gen31.py step2 $E/s2k5_$((2026 + k)).jsonl --seed $((2026 + k)) --k 5 --batch 1 \
    --tasks $E/offline51.txt >> $E/s2k5_$((2026 + k))b.log 2>&1 &
done
wait
python vote31.py --s1 $D/v31_s1.jsonl --s2a $E/s2k5_2026.jsonl --s2b $E/s2k5_2027.jsonl --s4 $D/v31_s4.jsonl \
  > $E/k5_vote.log 2>&1
log "K5B END ($(grep offline $E/k5_vote.log))"
