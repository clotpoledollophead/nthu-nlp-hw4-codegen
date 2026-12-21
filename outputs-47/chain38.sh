#!/bin/bash
# 12-21: V37 rerun -> 5-shot step-2 check (offline 51 only) -> V38 (route more tasks to Qwen3-8B), one after another.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O=$ROOT/outputs-47; D=$O/v31; E=$O/v38
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
log() { echo "$(date -Is) $*" >> $O/status.log; }
cd $O; mkdir -p $E

bash v37.sh

# 5-shot check: 7B step 2 with 5 Jaccard shots on the 51 offline tasks, seeds 2026 (GPU0) and 2027 (GPU1);
# compared with the 3-shot files on the same tasks (vote31's step2_s2026 stage and steps1-2)
log "K5 START 5-shot step-2 check (offline 51)"
python - $D $E <<'EOF'
import csv, json, sys
from pathlib import Path
D, E = Path(sys.argv[1]), Path(sys.argv[2])
test = {r["task_id"] for r in csv.DictReader(open(D.parent / "submission-v31.csv"))}
ids = [json.loads(l)["task_id"] for l in open(D / "v31_s1.jsonl")]
(E / "offline51.txt").write_text("\n".join(t for t in ids if t not in test) + "\n")
EOF
for k in 0 1; do
  CUDA_VISIBLE_DEVICES=$k python gen31.py step2 $E/s2k5_$((2026 + k)).jsonl --seed $((2026 + k)) --k 5 \
    --tasks $E/offline51.txt > $E/s2k5_$((2026 + k)).log 2>&1 &
done
wait
python vote31.py --s1 $D/v31_s1.jsonl --s2a $E/s2k5_2026.jsonl --s2b $E/s2k5_2027.jsonl --s4 $D/v31_s4.jsonl \
  > $E/k5_vote.log 2>&1
log "K5 END ($(grep offline $E/k5_vote.log))"

# V38: V31 with routing threshold 1.0 (every task whose step-1 + seed-2026 groups are not unanimous goes to Qwen3-8B)
log "v38 START route share 1.0 on V31's candidates"
python vote31.py --s1 $D/v31_s1.jsonl --s2a $D/s2_2026.jsonl --s2b $D/s2_2027.jsonl --share 1.0 \
  --route-out $D/v38_route.txt > $D/v38_route.log 2>&1
python - $D <<'EOF'
import csv, json
from pathlib import Path
import sys
D = Path(sys.argv[1])
test = {r["task_id"] for r in csv.DictReader(open(D.parent / "submission-v31.csv"))}
done = {json.loads(l)["task_id"] for f in D.glob("s4_g*.jsonl") for l in open(f)}
todo = [t for t in (D / "v38_route.txt").read_text().split() if t not in done]
todo.sort(key=lambda t: t in test)  # offline tasks first, so their score is known early
for k in (0, 1): (D / f"v38_todo_g{k}.txt").write_text("\n".join(todo[k::2]) + "\n")
print(len(todo), "new tasks for step 4,", sum(t not in test for t in todo), "offline")
EOF
log "v38 step3: $(wc -l < $D/v38_route.txt) routed; step 4 start"
for k in 0 1; do
  CUDA_VISIBLE_DEVICES=$k python gen31.py step4 $D/s4_g$k.jsonl --tasks $D/v38_todo_g$k.txt >> $D/s4_g$k.log 2>&1 &
done
wait
python - $D <<'EOF'
import json, sys
from pathlib import Path
D = Path(sys.argv[1])
routed = set((D / "v38_route.txt").read_text().split())
xs = [l for f in sorted(D.glob("s4_g*.jsonl")) for l in open(f) if json.loads(l)["task_id"] in routed]
(D / "v38_s4.jsonl").write_text("".join(xs))
EOF
python vote31.py --s1 $D/v31_s1.jsonl --s2a $D/s2_2026.jsonl --s2b $D/s2_2027.jsonl --s4 $D/v38_s4.jsonl \
  --csv $O/submission-v38.csv > $D/v38_vote.log 2>&1 && log "v38 END -> submission-v38.csv" || log "v38 FAIL vote"
log "CHAIN38 DONE"
