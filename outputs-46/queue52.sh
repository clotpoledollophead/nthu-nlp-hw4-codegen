#!/bin/bash
# Queue 52 (2026-12-13 night): E120, V21 rerun on the 600 test tasks + 131 offline tasks with new sampling seeds.
# Number seeds with special meanings (諧音梗). The few-shot examples stay SEED 2026, as in V21; only sampling changes.
# Each seed: Seed-Coder-8B and Coder-7B (bench21.py --test), offline vote, and a submission CSV with V21's vote.
# Usage: queue52.sh GPU WAIT_MARKER SEED...
GPU=$1; WAIT=$2; shift 2
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O21=$ROOT/outputs-21; O=$ROOT/outputs-46; M=/workspace/hf_cache/models
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=$GPU
cd $ROOT
log() { echo "$(date -Is) $*" >> $O/status.log; }
until grep -q "$WAIT" $O/status.log; do sleep 60; done
for s in "$@"; do
  log "START E120 V21 seed $s (GPU $GPU)"
  python $O21/bench21.py v21t-c7-s$s Qwen/Qwen2.5-Coder-7B-Instruct --inference-only --test --sample-seed $s > $O21/v21t-c7-s$s.log 2>&1 \
  && python $O21/bench21.py v21t-sc-s$s $M/Seed-Coder-8B-Instruct --inference-only --batch 2 --test --sample-seed $s > $O21/v21t-sc-s$s.log 2>&1 \
  || { log "FAIL E120 V21 seed $s"; continue; }
  python $O/sub46.py $O/submission-v21-seed$s.csv $O21/raw-21_v21t-sc-s$s.jsonl $O21/raw-21_v21t-c7-s$s.jsonl > $O/v21seed-s$s.log 2>&1
  off=$(cd $ROOT/outputs-45 && python $O/v21seed46.py $O21/raw-21_v21t-sc-s$s.jsonl $O21/raw-21_v21t-c7-s$s.jsonl 2>&1 | grep "E120")
  diff=$(python3 -c "
import csv;L=lambda p:{r[0]:r[1] for r in list(csv.reader(open(p)))[1:]}
a=L('$ROOT/outputs-v21/submission-21.csv');b=L('$O/submission-v21-seed$s.csv');print(sum(a[k]!=b.get(k) for k in a))")
  log "DONE E120 V21 seed $s: $off; test differs from V21 on $diff/600; $(tail -1 $O/v21seed-s$s.log | cut -c1-70)"
done
log "Q52 GPU$GPU END"
