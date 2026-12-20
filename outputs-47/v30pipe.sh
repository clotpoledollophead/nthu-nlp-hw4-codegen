#!/bin/bash
# V30 pipeline: V30's best 1.5B LoRA setting as V29 step 1, then V29's remaining steps.
#   step 1  retrain the best V30 setting (weights were not kept), generate test 600 + dev 31 with infer23
#           (same V3 prompt sft24 trains with; 1 greedy + 8 samples at T=1.0)
#   step 2  reuse the V29 7B pools (raw-21_repro-step2-c7-s2026/s2027)
#   step 3  plain vote, 1 vote per candidate (sub142 FILTER=0)
#   step 4  skipped: Qwen3-8B is not available locally
# For comparison the V29 step-1 adapter (repro-step1/adapter-epoch5) goes through the same steps.
# Best setting = highest mean vote/51 over epochs 1-8 (one training seed); epoch = that run's best epoch (ties: later).
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O=$ROOT/outputs-47; O21=$ROOT/outputs-21; O23=$ROOT/outputs-23
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=${GPU:-0}
log() { echo "$(date -Is) $*" >> $O/status.log; }
until [ $(grep -c "V30 GPU. slot . END" $O/status.log) -ge 8 ]; do sleep 120; done
cd $O; python v30score.py > v30/score_final.txt 2>&1
read cfg ep r lr b <<< $(python - <<'EOF'
import csv, re, collections
rows = list(csv.DictReader(open("/home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v30/all_results.tsv"), delimiter="\t"))
by = collections.defaultdict(dict)
for x in rows: by[x["config"]][int(x["epoch"])] = float(x["vote51"])
full = {c: e for c, e in by.items() if len(e) == 8}
best = max(full, key=lambda c: sum(full[c].values()) / 8)
ep = max(full[best], key=lambda e: (full[best][e], e))
r, lr, b = re.match(r"r(\d+)-lr([0-9.e-]+)-b(\d+)", best).groups()
print(best, ep, r, lr, b)
EOF
)
log "V30 PIPE START best=$cfg epoch=$ep (GPU$CUDA_VISIBLE_DEVICES)"
cd $ROOT
python outputs-24/sft24.py ref --model Qwen/Qwen2.5-Coder-1.5B-Instruct --rank $r --lr $lr --batch $b --epochs $ep \
  --train-seed 2026 --no-eval0 --out $O/v30/best > $O/v30/best.log 2>&1 || { log "V30 PIPE FAIL train"; exit 1; }
cd $O23
for pair in "v30best $O/v30/best/adapter-epoch$ep" "v29step1 $O/repro-step1/adapter-epoch5"; do
  read tag ad <<< "$pair"
  python infer23.py $tag Qwen/Qwen2.5-Coder-1.5B-Instruct --adapter $ad > $O/v30pipe_$tag.log 2>&1 \
    || { log "V30 PIPE FAIL infer $tag"; exit 1; }
  FILTER=0 python $O/sub142.py $O/submission-pipe_$tag.csv $O23/raw-23_${tag}_test.jsonl \
    $O21/raw-21_repro-step2-c7-s2026.jsonl $O21/raw-21_repro-step2-c7-s2027.jsonl >> $O/v30pipe_$tag.log 2>&1 \
    || { log "V30 PIPE FAIL vote $tag"; exit 1; }
done
log "V30 PIPE END best=$cfg epoch=$ep -> submission-pipe_v30best.csv (compare submission-pipe_v29step1.csv)"
