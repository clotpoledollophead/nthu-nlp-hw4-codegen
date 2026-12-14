#!/bin/bash
# Queue 60 (2026-12-14): E134, test-set answers (600 test + 131 offline tasks) for the two E127/E129 candidates,
# then the submission CSVs with V21's vote (sub46.py; reproduces submission-21.csv byte for byte with V21's answers).
#   submission-29a.csv: both models, prompt repeated twice      (Seed-Coder x2 + Coder-7B x2)
#   submission-29b.csv: Seed-Coder docstring + Coder-7B x2
# Usage: queue60.sh GPU WAIT_MARKER JOB...  (JOB = c7r2 | scr2 | scds)
GPU=$1; WAIT=$2; shift 2
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O21=$ROOT/outputs-21; O=$ROOT/outputs-47
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=$GPU
cd $ROOT
log() { echo "$(date -Is) $*" >> $O/status.log; }
bench() { local t=$1; shift; log "START $t (GPU $GPU)"
  python $O21/bench21.py $t "$@" > $O/$t.log 2>&1 && log "DONE $t: $(grep 'greedy .*vote' $O/$t.log | tail -1)" || log "FAIL $t"; }
until grep -qE "$WAIT" $O/status.log; do sleep 60; done
for j in "$@"; do case $j in
  c7r2) bench t29-c7-repeat2 Qwen/Qwen2.5-Coder-7B-Instruct --inference-only --test --prompt-format repeat2 ;;
  scr2) bench t29-sc-repeat2 /workspace/hf_cache/models/Seed-Coder-8B-Instruct --inference-only --batch 2 --test --prompt-format repeat2 ;;
  scds) bench t29-sc-docstring /workspace/hf_cache/models/Seed-Coder-8B-Instruct --inference-only --batch 2 --test --prompt-format docstring ;;
esac; done
log "Q60 GPU$GPU END"
if [ $GPU = 0 ]; then
  until grep -q "Q60 GPU1 END" $O/status.log; do sleep 60; done
  for v in "29a t29-sc-repeat2 t29-c7-repeat2" "29b t29-sc-docstring t29-c7-repeat2"; do
    set -- $v
    python $ROOT/outputs-46/sub46.py $O/submission-$1.csv $O21/raw-21_$2.jsonl $O21/raw-21_$3.jsonl > $O/sub-$1.log 2>&1
    d=$(python3 -c "
import csv;L=lambda p:{r[0]:r[1] for r in list(csv.reader(open(p)))[1:]}
a=L('$ROOT/outputs-v21/submission-21.csv');b=L('$O/submission-$1.csv');print(sum(a[k]!=b.get(k) for k in a))")
    log "DONE CSV submission-$1.csv: $(tail -1 $O/sub-$1.log | cut -c1-90); differs from V21 on $d/600"
  done
fi
