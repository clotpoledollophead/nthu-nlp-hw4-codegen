#!/bin/bash
# V78 = V77's samples + --rules78 (usual "nothing found" value, capital letters for named fixed words). CPU only: the GPUs are down,
# so the step-7 checks of tasks whose winning program changed are left out (listed in v78v/no_checks.txt). Written with Claude.
cd "$(dirname "$0")"; export HW4_CLARIFY=74 HW4_SLOW=1 CUDA_VISIBLE_DEVICES=; PY=../../.venv5/bin/python; D=../v78v
$PY vote47.py vote --dir $D --rules78 --no-s1 --num35 $D/q35.jsonl --list35 > $D/vote.log 2>&1 || exit 1
$PY - <<'PYEOF' > $D/checks.log
import json
J = lambda p: [json.loads(l) for l in open(p)]
old = {x["id"]: x["messages"] for x in J("../v77v/q7_in.jsonl")}; new = {x["id"]: x["messages"] for x in J("../v78v/q7_in.jsonl")}
keep = [x for x in J("../v77v/q7_out.jsonl") if new.get(x["id"]) == old.get(x["id"])]
open("../v78v/q7_out.jsonl", "w").write("".join(json.dumps(x) + "\n" for x in keep)); have = {x["id"] for x in keep}
lost = sorted({i.split("|")[0] for i in new if i not in have}); open("../v78v/no_checks.txt", "w").write("\n".join(lost) + "\n")
print("checks kept", len(keep), "of", len(new), "| tasks without checks:", lost)
PYEOF
$PY vote47.py final --dir $D --rules78 --csv ../submission-v78.csv > $D/final.log 2>&1
echo "exit $?" >> $D/final.log
