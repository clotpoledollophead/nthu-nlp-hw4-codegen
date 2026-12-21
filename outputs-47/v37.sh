#!/bin/bash
# V37: the V31 pipeline with Seed-Coder-8B-Instruct in step 2 instead of Qwen2.5-Coder-7B (3 models: 1.5B LoRA,
# Seed-Coder-8B, Qwen3-8B; user 12-21: "Replace the 7B").
#   step 1  V31's candidates as they are (v31/v31_s1.jsonl: q/v LoRA r32 lr2e-4 b4 epoch 3, 10 per task)
#   step 2  gen31 step2 --model Seed-Coder-8B-Instruct: same prompt as the 7B (Jaccard 3-shot + call list), 20 samples,
#           T=0.8 / top_p 0.95 / 512 tokens, seeds 2026 (GPU0) and 2027 (GPU1) in parallel; resumable
#   step 3  vote31 route: largest group of step-1 10 + Seed seed-2026 20 under 90% -> step 4
#   step 4  Qwen3-8B on routed tasks not yet in the shared cache v31/s4_g*.jsonl
#   vote    1 vote per 1.5B/Seed candidate, 10 per Qwen3 candidate -> submission-v37.csv
VER=v37
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O=$ROOT/outputs-47; D=$O/v31
SEED=/workspace/hf_cache/models/Seed-Coder-8B-Instruct
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
log() { echo "$(date -Is) $*" >> $O/status.log; }
fail() { log "$VER FAIL $*"; exit 1; }
cd $O
NT=651
lines() { [ -f "$1" ] && wc -l < "$1" || echo 0; }

# (12-21 10:02 first start: Q91 was still on GPU0 -> seed 2026 OOM; seed 2027 finished. The rerun has no Q91 wait.)
log "$VER START step2 = Seed-Coder-8B-Instruct (replaces the 7B), step1 = v31_s1"
# each seed's missing tasks are split over both GPUs into part files, then appended to the seed's file
for s in 2026 2027; do
  [ $(lines $D/s2seed_$s.jsonl) -ge $NT ] && continue
  python - $D $s <<'EOF2'
import json, sys
from pathlib import Path
D, s = Path(sys.argv[1]), sys.argv[2]
f = D / f"s2seed_{s}.jsonl"
done = {json.loads(l)["task_id"] for l in open(f)} if f.exists() else set()
ids = [json.loads(l)["task_id"] for l in open(D / "v31_s1.jsonl")]
todo = [t for t in ids if t not in done]
for k in (0, 1): (D / f"s2seed_{s}_todo{k}.txt").write_text("\n".join(todo[k::2]) + "\n")
EOF2
  for k in 0 1; do
    CUDA_VISIBLE_DEVICES=$k python gen31.py step2 $D/s2seed_${s}_part$k.jsonl --model $SEED --seed $((s + 100 * k)) \
      --batch 1 --tasks $D/s2seed_${s}_todo$k.txt >> $D/s2seed_${s}_part$k.log 2>&1 &
  done
  wait
  cat $D/s2seed_${s}_part0.jsonl $D/s2seed_${s}_part1.jsonl >> $D/s2seed_$s.jsonl
done
for s in 2026 2027; do [ $(lines $D/s2seed_$s.jsonl) -ge $NT ] || fail "seed-coder step2 s$s"; done
log "$VER steps 1-2 done"

python vote31.py --s1 $D/v31_s1.jsonl --s2a $D/s2seed_2026.jsonl --s2b $D/s2seed_2027.jsonl \
  --route-out $D/${VER}_route.txt > $D/${VER}_route.log 2>&1 || fail "route"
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
python vote31.py --s1 $D/v31_s1.jsonl --s2a $D/s2seed_2026.jsonl --s2b $D/s2seed_2027.jsonl --s4 $D/${VER}_s4.jsonl \
  --csv $O/submission-$VER.csv > $D/${VER}_vote.log 2>&1 || fail "vote"
log "$VER END -> submission-$VER.csv ($(head -1 $D/${VER}_vote.log))"
