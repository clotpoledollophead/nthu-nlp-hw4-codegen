"""E242: quality of the verdicts on pairs from the rewritten disputed test tasks, measured with the blind reading of E248 (used only to compare methods). Score = share "only V87 contradicts" - share "only the
challenger contradicts", per file and for the mean of the files. Usage: pairs242.py PAIRS.json ANSWERS.jsonl [ANSWERS.jsonl ...]. Written with Claude."""
import os, sys; A2_ = [os.path.abspath(p) for p in sys.argv[1:]]; sys.argv = sys.argv[:1]; H2 = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H2, os.path.join(H2, "../e248")]
from eval248 import *
import re
PR = json.load(open(A2_[0])); SP = json.load(open(f"{O8}/e247/split247lm.json"))
def verdict(x):
    m = re.findall(r"contradicts?\W{0,8}\s*(?:result\s*)?(A|B|both|neither|none)\b", x, re.I); return m[-1].lower() if m else None
sc = {}
for p in A2_[1:]:
    n = os.path.basename(p); T = {}
    for r in map(json.loads, open(p)):
        k, order = r["id"].rsplit("|", 1)
        for x in r["texts"]: v = verdict(x); T.setdefault(k, []).append(0 if v in (None, "both", "neither", "none") else (1 if (v == "a") == (order == "vo") else -1))
    sc[n] = {k: sum(v) / len(v) for k, v in T.items() if k in PR}
if len(sc) > 1: ks = set.intersection(*(set(d) for d in sc.values())); sc["mean of all files"] = {k: sum(d[k] for d in sc.values()) / len(sc) for k in ks}
side = {}
for k, p in PR.items():
    t = k.split("|")[1]
    if t in OK and SP["test"][t] < SP["cut"]: a, b = V.K(p["v87"]) in OK[t], V.K(p["other"]) in OK[t]; side[k] = "both" if a and b else "v87" if a else "other" if b else "neither"
print("pairs on read tasks:", Counter(side.values()))
for n, d in sc.items():
    g = lambda s: sorted(d[k] for k in d if side.get(k) == s); a, b = g("other"), g("v87"); auc = sum((x > y) + .5 * (x == y) for x in a for y in b) / max(len(a) * len(b), 1); line = f"{n:34s} challenger right {len(a)} (mean {sum(a) / max(len(a), 1):+.2f}), V87 right {len(b)} (mean {sum(b) / max(len(b), 1):+.2f}), separation {auc:.2f} |"
    for lim in (0.0, 0.25, 0.5, 0.75): up = [k for k in d if d[k] >= lim and d[k] > 0]; line += f" >= {lim}: right {sum(side.get(k) == 'other' for k in up)} wrong {sum(side.get(k) == 'v87' for k in up)};"
    print(line); print("      challenger right:", " ".join(f"{k.split('|')[1][5:]}({d[k]:+.2f})" for k in d if side.get(k) == "other"), "| highest where V87 is right:", " ".join(f"{k.split('|')[1][5:]}({d[k]:+.2f})" for k in sorted((k for k in d if side.get(k) == "v87"), key=lambda k: -d[k])[:8]), "| not in the reading list:", " ".join(f"{k.split('|')[1][5:]}({d[k]:+.2f})" for k in d if k not in side and SP["test"][k.split("|")[1]] < SP["cut"]))
