"""E261, step 1: results that appear only when the rule cards are shown. For every rewritten test task and labelled task: results of the programs written with cards (Coder-7B: S2, or C2 where the cards stayed the same; N8C, N9C)
that differ from V87's answer and from every challenger of E242's pairs. A new result needs 15% of Coder-7B's programs or 3 of the 16 programs without thinking. Writes new257.json {task key: [{"o": outputs, "from": shares}]}.
No label is used for the choice; the printout compares with my reading list. Written with Claude."""
import sys, os, json; sys.argv = sys.argv[:1]; O = os.path.abspath(".."); H = os.getcwd(); sys.path.insert(0, O + "/e248"); os.chdir(O + "/e248"); from eval248 import *
from collections import Counter
P = {}
for f in ("test_rw", "test_all", "lab", "lab2"): P.update(json.load(open(f"{O}/e242/{f}.jsonl.pairs.json")))
lm = json.load(open(f"{O}/e247/split247lm.json")); D = json.load(open(f"{H}/outs257.json")); KINDS = json.load(open(f"{H}/kinds257.json")); P1 = json.load(open(f"{O}/e221/pool221.json")); pool = lambda s, t: V.TEST[t] if s == "test" else P1[t] if s == "orig" else V.VAL[t]
OUT = {}; seen = Counter(); KNOWN = {"MBPP/" + t for t in "26 104 106 387 534 651 951 128 143 218 241 243 374 391 411 452 490 652 709 838 857 899 906 907".split()}  # affected tasks, for the printout only
for key, w in KINDS.items():
    s, t = key.split("|")
    if s == "test" and lm["test"][t] >= lm["cut"]: continue
    a = V.answer(pool(s, t)); known = {V.K(a)} | {V.K(p["other"]) for k, p in P.items() if k.startswith(key + "|")}; R = {}
    src = {"7B": D.get(f"S2|{key}|0") if w == "new" else D.get(f"C2|{key}|0") if w == "same" else None, "8B": D.get(f"N8C|{key}|0"), "9B": D.get(f"N9C|{key}|0")}
    for n, L in src.items():
        for o in L or ():
            if o and not V.none(o) and len(o) == len(a): r = R.setdefault(V.K(o), {"o": o, "from": Counter()}); r["from"][n] += 1
    keep = [r for k, r in R.items() if k not in known and (r["from"]["7B"] >= .15 * len(src["7B"] or [1] * 40) or r["from"]["8B"] + r["from"]["9B"] >= 3)]; seen[s, bool(keep)] += 1
    if keep: OUT[key] = [{"o": r["o"], "from": dict(r["from"])} for r in sorted(keep, key=lambda r: -(r["from"]["7B"] / 40 + (r["from"]["8B"] + r["from"]["9B"]) / 16))[:2]]
json.dump(OUT, open(f"{H}/new257.json", "w")); print(dict(seen), "| new results:", sum(map(len, OUT.values())))
for key, L in OUT.items():
    s, t = key.split("|")
    if s == "test" and t in KNOWN: print("  affected", t[5:], [("= V85" if V.K(r["o"]) == V.K(V.V85[t]) else "other", r["from"]) for r in L])
fit = [(t, r["from"]) for key, L in OUT.items() if (t := key.split("|")[1]) in OK and key.startswith("test") for r in L if V.K(r["o"]) in OK[t]]; print("right by the reading list:", [(t[5:], f) for t, f in fit])
