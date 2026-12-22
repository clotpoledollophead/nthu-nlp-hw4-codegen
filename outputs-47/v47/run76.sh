#!/bin/bash
# V76 = V74's samples + larger limits for programs that return nothing (HW4_SLOW=1, common47.py) + Qwen3.5-9B votes on lists of
# numbers (--list35). Exactly the commands that made submission-v76.csv on 12-23 (they were started by hand; step 7 ran inside
# run77.sh). Only 473 and 907 need new step-7 checks, because only their voted programs differ from V74.
# Usage: bash run76.sh GPU
cd /home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v47
PY=../../.venv5/bin/python; VP=../../.venv-vllm/bin/python; A=../v74; D=../v76v; mkdir -p $D; set -e
export HF_HOME=/workspace/hf_cache HF_HUB_OFFLINE=1 HW4_CLARIFY=74 HW4_SLOW=1
for f in s1 s2_2026 s2_2027 q4_out q5_out q35; do cp $A/$f.jsonl $D/; done
$PY vote47.py vote --dir $D --rules73 --no-s1 --num35 $D/q35.jsonl --list35 > $D/vote.log 2>&1
python3 - $A $D <<'P'
import json, sys
A, D = sys.argv[1:]; J = lambda p: [json.loads(l) for l in open(p)]; W = lambda p, xs: open(p, "w").write("".join(json.dumps(x) + "\n" for x in xs))
a, b = ({y["task_id"]: y["code"] for y in J(f"{d}/voted.jsonl")} for d in (A, D)); ch = {t for t in b if a[t] != b[t]}
W(f"{D}/q7_out.jsonl", [y for y in J(f"{A}/q7_out.jsonl") if y["id"].split("|")[0] not in ch])
W(f"{D}/q7_redo.jsonl", [y for y in J(f"{D}/q7_in.jsonl") if y["id"].split("|")[0] in ch]); print("new step-7 checks for", sorted(ch))
P
CUDA_VISIBLE_DEVICES=$1 $VP q47.py $D/q7_redo.jsonl $D/q7_redo_out.jsonl --long > $D/q7.log 2>&1
cat $D/q7_redo_out.jsonl >> $D/q7_out.jsonl
$PY vote47.py final --dir $D --rules73 --csv ../submission-v76.csv > $D/final.log 2>&1
