#!/bin/bash
# V33: the REPRODUCE.md method with step 1 trained exactly as V30 tuned it (LoRA on all 7 projection modules, V3 3-shot
# prompt, V30 eval settings), rank/lr/batch/epoch = V30 best. Steps 2-4 and the vote = V31 (shared caches).
# Usage: v33.sh v33 v30
#                                       v32.sh runs v31.sh v32 v32 after the q/v 0-shot grid
#   step 1  sft24 with REPRODUCE.md's setup: LoRA on q/v only, 0-shot, eval = 10 samples at T=0.8/top_p 0.95;
#           rank/lr/batch/epochs = GRID_DIR's best (highest mean vote/51 over epochs 1-8, tie: higher best-epoch score;
#           epoch = its best epoch, ties later)
#           then gen31 step1 (10 candidates per task)
#   step 2  gen31 step2, Qwen2.5-Coder-7B, Jaccard 3-shot + call list, 20 samples, seeds 2026 and 2027
#           (shared by all versions: v31/s2_<seed>.jsonl, resumable)
#   step 3  vote31 route: largest group of step-1 10 + seed-2026 20 under 90% -> step 4
#   step 4  gen31 step4, Qwen3-8B thinking, 4 samples, on the routed tasks (cached across versions in v31/s4_g*.jsonl)
#   vote    vote31: 1 vote per 1.5B/7B candidate, 10 per Qwen3 candidate -> submission-<VER>.csv
VER=$1; GRID=$2
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O=$ROOT/outputs-47; D=$O/v31
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
log() { echo "$(date -Is) $*" >> $O/status.log; }
fail() { log "$VER FAIL $*"; exit 1; }
mkdir -p $D; cd $O
NT=651  # 600 test + dev 31 + holdout 20
lines() { [ -f "$1" ] && wc -l < "$1" || echo 0; }

python v30score.py $GRID > $GRID/score_final.txt 2>&1 || fail "score $GRID"
read cfg ep r lr b <<< $(python - "$O/$GRID/all_results.tsv" <<'EOF'
import csv, re, sys, collections
rows = list(csv.DictReader(open(sys.argv[1]), delimiter="\t"))
by = collections.defaultdict(lambda: collections.defaultdict(list))
for x in rows: by[x["config"]][int(x["epoch"])].append(float(x["vote51"]))
full = {c: {e: sum(v) / len(v) for e, v in es.items()} for c, es in by.items() if len(es) == 8}
best = max(full, key=lambda c: (round(sum(full[c].values()) / 8, 6), max(full[c].values())))  # tie: higher best epoch
ep = max(full[best], key=lambda e: (full[best][e], e))
r, lr, b = re.match(r"r(\d+)-lr([0-9.e-]+)-b(\d+)", best).groups()
print(best, ep, r, lr, b)
EOF
)
[ -n "$ep" ] || fail "no complete config in $GRID"
log "$VER START step1 = $GRID best $cfg epoch $ep (all modules, 3-shot, as in V30)"

# step 2 on GPU1 while step 1 trains on GPU0 (step 2 does not depend on step 1)
( [ $(lines $D/s2_2026.jsonl) -ge $NT ] || CUDA_VISIBLE_DEVICES=1 python gen31.py step2 $D/s2_2026.jsonl --seed 2026 \
    >> $D/s2_2026.log 2>&1 ) &
P2=$!
cd $ROOT
CUDA_VISIBLE_DEVICES=0 python outputs-24/sft24.py ref --model Qwen/Qwen2.5-Coder-1.5B-Instruct \
  --rank $r --lr $lr --batch $b --epochs $ep --train-seed 2026 --no-eval0 \
  --out $D/${VER}_step1 > $D/${VER}_step1.log 2>&1 \
  || fail "step1 train"
cd $O
rm -f $D/${VER}_s1.jsonl
CUDA_VISIBLE_DEVICES=0 python gen31.py step1 $D/${VER}_s1.jsonl --shots3 --adapter $D/${VER}_step1/adapter-epoch$ep \
  > $D/${VER}_s1.log 2>&1 || fail "step1 gen"
[ $(lines $D/s2_2027.jsonl) -ge $NT ] || CUDA_VISIBLE_DEVICES=0 python gen31.py step2 $D/s2_2027.jsonl --seed 2027 \
  >> $D/s2_2027.log 2>&1 || fail "step2 s2027"
wait $P2
[ $(lines $D/s2_2026.jsonl) -ge $NT ] || fail "step2 s2026"
log "$VER steps 1-2 done"

# step 3: route
python vote31.py --s1 $D/${VER}_s1.jsonl --s2a $D/s2_2026.jsonl --s2b $D/s2_2027.jsonl \
  --route-out $D/${VER}_route.txt > $D/${VER}_route.log 2>&1 || fail "route"
# step 4: routed tasks not yet cached, split over the two GPUs
python - $D $VER <<'EOF'
import json, sys
from pathlib import Path
D, V = Path(sys.argv[1]), sys.argv[2]
done = {json.loads(l)["task_id"] for f in D.glob("s4_g*.jsonl") for l in open(f)}
todo = [t for t in (D / f"{V}_route.txt").read_text().split() if t not in done]
for k in (0, 1): (D / f"{V}_todo_g{k}.txt").write_text("\n".join(todo[k::2]) + "\n")
print(len(todo), "tasks for step 4")
EOF
log "$VER step3: $(wc -l < $D/${VER}_route.txt) routed; step 4 start"
for k in 0 1; do
  CUDA_VISIBLE_DEVICES=$k python gen31.py step4 $D/s4_g$k.jsonl --tasks $D/${VER}_todo_g$k.txt >> $D/s4_g$k.log 2>&1 &
done
wait || true
python - $D $VER <<'EOF'
import json, sys
from pathlib import Path
D, V = Path(sys.argv[1]), sys.argv[2]
routed = set((D / f"{V}_route.txt").read_text().split())
xs = [l for f in sorted(D.glob("s4_g*.jsonl")) for l in open(f) if json.loads(l)["task_id"] in routed]
(D / f"{V}_s4.jsonl").write_text("".join(xs))
print(len(xs), "of", len(routed), "routed tasks have step-4 candidates")
EOF
python vote31.py --s1 $D/${VER}_s1.jsonl --s2a $D/s2_2026.jsonl --s2b $D/s2_2027.jsonl --s4 $D/${VER}_s4.jsonl \
  --csv $O/submission-$VER.csv > $D/${VER}_vote.log 2>&1 || fail "vote"
log "$VER END -> submission-$VER.csv ($(head -1 $D/${VER}_vote.log))"
