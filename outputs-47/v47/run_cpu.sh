#!/bin/bash
# Build version N on the CPU from V77's saved samples:  run_cpu.sh N "FLAGS FOR vote47.py"
# Step-7 checks are reused from V76, V77 and V78 where the prompt is unchanged; tasks without checks are listed in no_checks.txt.
# Generative AI usage: written with help from Claude (Anthropic).
cd "$(dirname "$0")" || exit 1; export HW4_CLARIFY=74 HW4_SLOW=1 CUDA_VISIBLE_DEVICES=; PY=../../.venv5/bin/python; N=$1; F=$2; D=../v${N}v
mkdir -p $D; for f in q35 q4_out q5_out s1 s2_2026 s2_2027; do [ -e $D/$f.jsonl ] || ln -s ../v77v/$f.jsonl $D/$f.jsonl; done
$PY vote47.py vote --dir $D $F --no-s1 --num35 $D/q35.jsonl --list35 > $D/vote.log 2>&1 || { echo "vote failed" >> $D/final.log; exit 1; }
$PY - $D <<'PYEOF' > $D/checks.log
import json, os, sys
D = sys.argv[1]; J = lambda p: [json.loads(l) for l in open(p)] if os.path.exists(p) else []
new = {x["id"]: x["messages"] for x in J(f"{D}/q7_in.jsonl")}; keep = {}
for v in ("v77v", "v76v", "v78v"):
    old = {x["id"]: x["messages"] for x in J(f"../{v}/q7_in.jsonl")}
    for x in J(f"../{v}/q7_out.jsonl"):
        if x["id"] in new and x["id"] not in keep and new[x["id"]] == old.get(x["id"]): keep[x["id"]] = x
open(f"{D}/q7_out.jsonl", "w").write("".join(json.dumps(x) + "\n" for x in keep.values()))
lost = sorted({i.split("|")[0] for i in new if i not in keep}); open(f"{D}/no_checks.txt", "w").write("\n".join(lost) + "\n")
print("checks kept", len(keep), "of", len(new), "| tasks without checks:", lost)
PYEOF
$PY vote47.py final --dir $D $F --csv ../submission-v$N.csv > $D/final.log 2>&1
echo "exit $?" >> $D/final.log
