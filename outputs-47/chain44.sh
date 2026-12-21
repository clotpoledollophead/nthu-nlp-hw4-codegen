#!/bin/bash
# 12-21: replaces chain40.sh after its phase-A generation (its two GPU job sequences keep running; this waits for them).
# Adds two ideas from EXPERIMENTS.md and runs the cheap test jobs before the two 7.5-hour ones (user's order).
#   V39  8 Qwen3 samples (second step-4 seed)          V40  Qwen3 with the Jaccard 3 shots
#   V41  Qwen3 predicts call outputs -> bonus votes   V42  Qwen3 judges close votes (both orders must agree)
#   V43  7B beam search (8 beams), top beam as the first candidate (E70)
#   V44  Qwen3 rewrites close-vote tasks after being told where the top two groups disagree (E95), 4 samples
# Each idea runs on the test tasks only if its offline final is >= V31's 42. Order: V42, V41, V43, V44, V39, V40.
ROOT=/home/S115065538/nthu-nlp-hw4-codegen; O=$ROOT/outputs-47; D=$O/v31; E=$O/v39
export PATH=$ROOT/.venv5/bin:$PATH HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false \
       PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
log() { echo "$(date -Is) $*" >> $O/status.log; }
cd $O
for p in "$@"; do while kill -0 $p 2>/dev/null; do sleep 60; done; done  # chain40's phase-A job sequences
log "CHAIN44 phase A2: V43 beam and V44 rewrite (offline)"
CUDA_VISIBLE_DEVICES=0 python gen31.py step2 $E/beam_off.jsonl --beams 8 --batch 1 --tasks $E/off_ids.txt > $E/beam_off.log 2>&1 &
CUDA_VISIBLE_DEVICES=1 python gen31.py step4 $E/hint_off_s4.jsonl --hint $E/hint_off.jsonl --tasks $E/hint_off_ids.txt > $E/hint_off_s4.log 2>&1 &
wait
python - $D $E <<'EOF'
import json, sys
from pathlib import Path
D, E = Path(sys.argv[1]), Path(sys.argv[2])
k3 = {json.loads(l)["task_id"]: l for l in open(E / "s4k3_off.jsonl")}
(E / "s4_v40off.jsonl").write_text("".join(k3.get(json.loads(l)["task_id"], l) for l in open(D / "v31_s4.jsonl")))
EOF
BASE="--s1 $D/v31_s1.jsonl --s2a $D/s2_2026.jsonl --s2b $D/s2_2027.jsonl"; S4=$D/v31_s4.jsonl
off() { python vote31.py $BASE "$@" 2>&1 | grep offline | sed 's/.*final \([0-9]*\).*/\1/'; }
S39=$(off --s4 $S4,$E/s4b_off.jsonl)
S40=$(off --s4 $E/s4_v40off.jsonl); S40ADD=$(off --s4 $S4,$E/s4k3_off.jsonl)
BEST41=0; LAM=0
for l in 2 5 10 20; do s=$(off --s4 $S4 --pred $E/pred_off.jsonl --lam $l); echo "V41 lam $l: $s" >> $E/phaseA.txt
  [ "$s" -gt "$BEST41" ] && { BEST41=$s; LAM=$l; }; done
S42=$(off --s4 $S4 --judge $E/judge_off.jsonl --top2-ratio 0.3); S42_2=$(off --s4 $S4 --judge $E/judge_off.jsonl --top2-ratio 0.2)
S43=$(off --s4 $S4 --first $E/beam_off.jsonl)
BEST44=0; W44=0
for w in 1 5 10; do s=$(off --s4 $S4 --extra $E/hint_off_s4.jsonl --extra-w $w); echo "V44 w $w: $s" >> $E/phaseA.txt
  [ "$s" -gt "$BEST44" ] && { BEST44=$s; W44=$w; }; done
echo "V39 $S39 | V40 replace $S40 add $S40ADD | V41 lam$LAM $BEST41 | V42 r0.3 $S42 r0.2 $S42_2 | V43 $S43 | V44 w$W44 $BEST44 (V31 42)" >> $E/phaseA.txt
log "CHAIN44 phase A: $(tail -1 $E/phaseA.txt)"

V31=42; PASS=""
split -n l/2 -d $E/routed_test.txt $E/rt_
if [ "$S42" -ge $V31 ]; then
  log "v42 START judge on 75 close test votes"
  split -n l/2 -d $E/judge_test_prompts.jsonl $E/jt_
  for k in 0 1; do CUDA_VISIBLE_DEVICES=$k python gen31.py raw $E/judge_test_$k.jsonl --prompts $E/jt_0$k > $E/judge_test_$k.log 2>&1 & done
  wait; cat $E/judge_off.jsonl $E/judge_test_0.jsonl $E/judge_test_1.jsonl > $E/judge_all.jsonl
  python vote31.py $BASE --s4 $S4 --judge $E/judge_all.jsonl --top2-ratio 0.3 --csv $O/submission-v42.csv > $E/v42_vote.log 2>&1
  log "v42 END -> submission-v42.csv ($(grep routed $E/v42_vote.log))"; PASS="$PASS V42"
fi
if [ "$BEST41" -ge $V31 ]; then
  log "v41 START Qwen3 predictions on contested test tasks (lam $LAM)"
  python - $E <<'EOF'
import json, sys
from pathlib import Path
E = Path(sys.argv[1])
ids = [x["task_id"] for x in map(json.loads, open(E / "top2_test.jsonl")) if x["ratio"] >= 0.1]
for k in (0, 1): (E / f"pred_test_ids{k}.txt").write_text("\n".join(ids[k::2]) + "\n")
EOF
  for k in 0 1; do CUDA_VISIBLE_DEVICES=$k python gen31.py pred $E/pred_test_$k.jsonl --tasks $E/pred_test_ids$k.txt > $E/pred_test_$k.log 2>&1 & done
  wait; cat $E/pred_off.jsonl $E/pred_test_0.jsonl $E/pred_test_1.jsonl > $E/pred_all.jsonl
  python vote31.py $BASE --s4 $S4 --pred $E/pred_all.jsonl --lam $LAM --csv $O/submission-v41.csv > $E/v41_vote.log 2>&1
  log "v41 END -> submission-v41.csv ($(grep routed $E/v41_vote.log))"; PASS="$PASS V41"
fi
if [ "$S43" -ge $V31 ]; then
  log "v43 START 7B beam-8 on 600 test tasks"
  python - $E <<'EOF'
import csv, sys
from pathlib import Path
E = Path(sys.argv[1])
ids = [r["task_id"] for r in csv.DictReader(open(E.parent / "submission-v31.csv"))]
for k in (0, 1): (E / f"beam_test_ids{k}.txt").write_text("\n".join(ids[k::2]) + "\n")
EOF
  for k in 0 1; do CUDA_VISIBLE_DEVICES=$k python gen31.py step2 $E/beam_test_$k.jsonl --beams 8 --batch 1 --tasks $E/beam_test_ids$k.txt > $E/beam_test_$k.log 2>&1 & done
  wait; cat $E/beam_off.jsonl $E/beam_test_0.jsonl $E/beam_test_1.jsonl > $E/beam_all.jsonl
  python vote31.py $BASE --s4 $S4 --first $E/beam_all.jsonl --csv $O/submission-v43.csv > $E/v43_vote.log 2>&1
  log "v43 END -> submission-v43.csv ($(grep routed $E/v43_vote.log))"; PASS="$PASS V43"
fi
if [ "$BEST44" -ge $V31 ]; then
  log "v44 START Qwen3 rewrite on 75 close test votes (w $W44)"
  split -n l/2 -d $E/hint_test_ids.txt $E/ht_
  for k in 0 1; do CUDA_VISIBLE_DEVICES=$k python gen31.py step4 $E/hint_test_s4_$k.jsonl --hint $E/hint_test.jsonl --tasks $E/ht_0$k > $E/hint_test_s4_$k.log 2>&1 & done
  wait; cat $E/hint_off_s4.jsonl $E/hint_test_s4_0.jsonl $E/hint_test_s4_1.jsonl > $E/hint_all_s4.jsonl
  python vote31.py $BASE --s4 $S4 --extra $E/hint_all_s4.jsonl --extra-w $W44 --csv $O/submission-v44.csv > $E/v44_vote.log 2>&1
  log "v44 END -> submission-v44.csv ($(grep routed $E/v44_vote.log))"; PASS="$PASS V44"
fi
if [ "$S39" -ge $V31 ]; then
  log "v39 START second Qwen3 seed on 420 routed test tasks"
  for k in 0 1; do CUDA_VISIBLE_DEVICES=$k python gen31.py step4 $E/s4b_test_$k.jsonl --seed 2027 --tasks $E/rt_0$k > $E/s4b_test_$k.log 2>&1 & done
  wait; cat $E/s4b_off.jsonl $E/s4b_test_0.jsonl $E/s4b_test_1.jsonl > $E/s4b_all.jsonl
  python vote31.py $BASE --s4 $S4,$E/s4b_all.jsonl --csv $O/submission-v39.csv > $E/v39_vote.log 2>&1
  log "v39 END -> submission-v39.csv ($(grep routed $E/v39_vote.log))"; PASS="$PASS V39"
fi
if [ "$S40" -ge $V31 ] || [ "$S40ADD" -ge $V31 ]; then
  log "v40 START 3-shot Qwen3 on 420 routed test tasks"
  for k in 0 1; do CUDA_VISIBLE_DEVICES=$k python gen31.py step4 $E/s4k3_test_$k.jsonl --shots4 --tasks $E/rt_0$k > $E/s4k3_test_$k.log 2>&1 & done
  wait; cat $E/s4k3_off.jsonl $E/s4k3_test_0.jsonl $E/s4k3_test_1.jsonl > $E/s4k3_all.jsonl
  if [ "$S40" -ge "$S40ADD" ]; then V40S4=$E/s4k3_all.jsonl; else V40S4=$S4,$E/s4k3_all.jsonl; fi
  python vote31.py $BASE --s4 $V40S4 --csv $O/submission-v40.csv > $E/v40_vote.log 2>&1
  log "v40 END -> submission-v40.csv ($(grep routed $E/v40_vote.log))"; PASS="$PASS V40"
fi
log "CHAIN44 DONE (test runs for:$PASS)"
