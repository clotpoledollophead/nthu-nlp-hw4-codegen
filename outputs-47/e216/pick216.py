"""E216's rule, fixed before the results: both models' majorities on the 24 tasks together >= 13 (plain prompts: 7); the best kind wins, a tie goes to the shorter reasoning. Prints the kind
or nothing. Written with Claude."""
import sys
from common216 import *
import schemes213 as V
from collections import Counter
good = {t: V.K(V.V85[t]) for t in KNOWN}; score, cut = Counter(), Counter()
for m in ("q35", "q3"):
    C = json.load(open(f"outs216_{m}.json"))
    for r in map(json.loads, open(f"known_{m}.jsonl")):
        kind, t = r["id"].split("|"); c = Counter(V.K(x) for x in C[r["id"]] if x and not V.none(x)); score[kind] += bool(c) and c.most_common(1)[0][0] == good[t]; cut[kind] += sum(r["cut"])
print(dict(score), dict(cut), file=sys.stderr); k = max(score, key=lambda k: (score[k], -cut[k])); print(k if score[k] >= 13 else "")
