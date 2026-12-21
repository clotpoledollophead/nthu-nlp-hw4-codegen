#!/bin/bash
# 12-21: four ways to give Qwen3-8B more of the work, each on top of V31 (same 3 models). Starts after the 5-shot rerun.
#   V39  8 Qwen3 samples: a second step-4 seed (2027) on the routed tasks, added to V31's 4
#   V40  Qwen3 with the Jaccard 3 shots in step 4 (gen31 --shots4), replacing V31's 0-shot step 4
#   V41  Qwen3 predicts each call's return value (gen31 pred); groups matching it get LAM votes per call
#        (only on tasks whose runner-up has >= 0.1 of the winner's votes)
#   V42  Qwen3 judge: on close votes (runner-up >= RATIO of the winner) Qwen3 picks between the top two groups' outputs,
#        asked in both orders; the pick is used only when both orders agree
# Phase A: offline 51 only (V39/V40 on V31's 33 routed offline tasks). Phase B: each idea whose offline final is
# >= V31's 42 runs on the test tasks -> submission-v39..v42.csv (each on top of V31 alone).
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O=$ROOT/outputs-47; D=$O/v31; E=$O/v39
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
log() { echo "$(date -Is) $*" >> $O/status.log; }
cd $O
until grep -qE "^[0-9T:+-]+ K5B END " status.log; do sleep 120; done
log "CHAIN40 START phase A (offline): V39 8 samples, V40 3-shot step 4, V41 predictions, V42 judge"
BASE="--s1 $D/v31_s1.jsonl --s2a $D/s2_2026.jsonl --s2b $D/s2_2027.jsonl"
python - $D $E <<'EOF'
import csv, sys
from pathlib import Path
D, E = Path(sys.argv[1]), Path(sys.argv[2])
test = {r["task_id"] for r in csv.DictReader(open(D.parent / "submission-v31.csv"))}
routed = (D / "v31_route.txt").read_text().split()
(E / "routed_off.txt").write_text("\n".join(t for t in routed if t not in test) + "\n")
(E / "routed_test.txt").write_text("\n".join(t for t in routed if t in test) + "\n")
EOF
( CUDA_VISIBLE_DEVICES=0 python gen31.py step4 $E/s4b_off.jsonl --seed 2027 --tasks $E/routed_off.txt > $E/s4b_off.log 2>&1
  CUDA_VISIBLE_DEVICES=0 python gen31.py pred $E/pred_off.jsonl --tasks $E/off_ids.txt > $E/pred_off.log 2>&1 ) &
( CUDA_VISIBLE_DEVICES=1 python gen31.py step4 $E/s4k3_off.jsonl --shots4 --tasks $E/routed_off.txt > $E/s4k3_off.log 2>&1
  CUDA_VISIBLE_DEVICES=1 python gen31.py raw $E/judge_off.jsonl --prompts $E/judge_off_prompts.jsonl > $E/judge_off.log 2>&1 ) &
wait
# V40 replaces step 4: offline tasks take the 3-shot candidates, test tasks keep V31's (only the offline score is read)
python - $D $E <<'EOF'
import csv, json, sys
from pathlib import Path
D, E = Path(sys.argv[1]), Path(sys.argv[2])
k3 = {json.loads(l)["task_id"]: l for l in open(E / "s4k3_off.jsonl")}
(E / "s4_v40off.jsonl").write_text("".join(k3.get(json.loads(l)["task_id"], l) for l in open(D / "v31_s4.jsonl")))
EOF
off() { python vote31.py $BASE "$@" 2>&1 | grep offline | sed 's/.*final \([0-9]*\).*/\1/'; }
S39=$(off --s4 $D/v31_s4.jsonl,$E/s4b_off.jsonl)
S40=$(off --s4 $E/s4_v40off.jsonl)
S40ADD=$(off --s4 $D/v31_s4.jsonl,$E/s4k3_off.jsonl)
BEST41=0; LAM=0
for l in 2 5 10 20; do s=$(off --s4 $D/v31_s4.jsonl --pred $E/pred_off.jsonl --lam $l); echo "lam $l: $s" >> $E/phaseA.txt
  [ "$s" -gt "$BEST41" ] && { BEST41=$s; LAM=$l; }; done
S42_2=$(off --s4 $D/v31_s4.jsonl --judge $E/judge_off.jsonl --top2-ratio 0.2)
S42_3=$(off --s4 $D/v31_s4.jsonl --judge $E/judge_off.jsonl --top2-ratio 0.3)
echo "V39 8 samples $S39 | V40 3-shot replace $S40, add $S40ADD | V41 best lam $LAM: $BEST41 | V42 judge r0.2 $S42_2, r0.3 $S42_3 (V31 42)" >> $E/phaseA.txt
log "CHAIN40 phase A: $(tail -1 $E/phaseA.txt)"

# Phase B: test runs for ideas that hold V31's offline 42; cheapest first
V31=42; S4="$D/v31_s4.jsonl"; PASS=""
split -n l/2 -d $E/routed_test.txt $E/rt_
if [ "$S42_3" -ge $V31 ]; then
  log "v42 START judge on 75 close test votes"
  split -n l/2 -d $E/judge_test_prompts.jsonl $E/jt_
  for k in 0 1; do CUDA_VISIBLE_DEVICES=$k python gen31.py raw $E/judge_test_$k.jsonl --prompts $E/jt_0$k > $E/judge_test_$k.log 2>&1 & done
  wait; cat $E/judge_off.jsonl $E/judge_test_0.jsonl $E/judge_test_1.jsonl > $E/judge_all.jsonl
  python vote31.py $BASE --s4 $S4 --judge $E/judge_all.jsonl --top2-ratio 0.3 --csv $O/submission-v42.csv > $E/v42_vote.log 2>&1
  log "v42 END -> submission-v42.csv ($(grep routed $E/v42_vote.log))"; PASS="$PASS judge"
fi
if [ "$BEST41" -ge $V31 ]; then
  log "v41 START Qwen3 predictions on contested test tasks (lam $LAM)"
  python - $E <<'EOF'
import json, sys
from pathlib import Path
E = Path(sys.argv[1])
ids = [x["task_id"] for x in map(json.loads, open(E / "top2_all.jsonl")) if x["ratio"] >= 0.1 and x["a_ok"] is None]
for k in (0, 1): (E / f"pred_test_ids{k}.txt").write_text("\n".join(ids[k::2]) + "\n")
print(len(ids))
EOF
  for k in 0 1; do CUDA_VISIBLE_DEVICES=$k python gen31.py pred $E/pred_test_$k.jsonl --tasks $E/pred_test_ids$k.txt > $E/pred_test_$k.log 2>&1 & done
  wait; cat $E/pred_off.jsonl $E/pred_test_0.jsonl $E/pred_test_1.jsonl > $E/pred_all.jsonl
  python vote31.py $BASE --s4 $S4 --pred $E/pred_all.jsonl --lam $LAM --csv $O/submission-v41.csv > $E/v41_vote.log 2>&1
  log "v41 END -> submission-v41.csv ($(grep routed $E/v41_vote.log))"; PASS="$PASS pred"
fi
if [ "$S39" -ge $V31 ]; then
  log "v39 START second Qwen3 seed on 420 routed test tasks"
  for k in 0 1; do CUDA_VISIBLE_DEVICES=$k python gen31.py step4 $E/s4b_test_$k.jsonl --seed 2027 --tasks $E/rt_0$k > $E/s4b_test_$k.log 2>&1 & done
  wait; cat $E/s4b_off.jsonl $E/s4b_test_0.jsonl $E/s4b_test_1.jsonl > $E/s4b_all.jsonl
  python vote31.py $BASE --s4 $S4,$E/s4b_all.jsonl --csv $O/submission-v39.csv > $E/v39_vote.log 2>&1
  log "v39 END -> submission-v39.csv ($(grep routed $E/v39_vote.log))"; PASS="$PASS 8samples"
fi
if [ "$S40" -ge $V31 ] || [ "$S40ADD" -ge $V31 ]; then
  log "v40 START 3-shot Qwen3 on 420 routed test tasks"
  for k in 0 1; do CUDA_VISIBLE_DEVICES=$k python gen31.py step4 $E/s4k3_test_$k.jsonl --shots4 --tasks $E/rt_0$k > $E/s4k3_test_$k.log 2>&1 & done
  wait; cat $E/s4k3_off.jsonl $E/s4k3_test_0.jsonl $E/s4k3_test_1.jsonl > $E/s4k3_all.jsonl
  if [ "$S40" -ge "$S40ADD" ]; then V40S4=$E/s4k3_all.jsonl; else V40S4=$S4,$E/s4k3_all.jsonl; fi
  python vote31.py $BASE --s4 $V40S4 --csv $O/submission-v40.csv > $E/v40_vote.log 2>&1
  log "v40 END -> submission-v40.csv ($(grep routed $E/v40_vote.log))"; PASS="$PASS 3shot"
fi
log "CHAIN40 DONE (test runs for:$PASS)"
