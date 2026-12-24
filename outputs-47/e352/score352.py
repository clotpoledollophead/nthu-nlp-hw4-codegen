"""E352: scores the comparisons on easier calls. Adds their verdict ("easy", -1 to 1) to the stored comparisons of BASE and writes them as TAG BASE + "e"; joined by task and result, not by number.
Usage: score352.py BASE NAME [MODES]   BASE: tag of the comparisons, e.g. _n92 (old judge text) or _nf (E326); NAME: facts or old. Generative AI usage: written with Claude."""
import json, os, re, subprocess, sys
BASE, NAME = sys.argv[1:3]; MODES = (sys.argv[3] if len(sys.argv) > 3 else "test style orig").split(); H = os.path.dirname(os.path.abspath(__file__)); NB = f"{H}/../v89nb"; J = lambda p: [json.loads(l) for l in open(p)] if os.path.exists(p) else []
A = {r["id"]: r for r in J(f"{H}/judge_out_{NAME}.jsonl")}
for m in MODES:
    f = f"{NB}/cache/comp_{m}{BASE}.json"; C = json.load(open(f)); own = json.load(open(f"{NB}/cache/comp_{m}_e352{NAME[0]}.json")); E = {}
    for k, c in own.items():
        v = [(p["b"] - p["a"]) * (1 if o == "old first" else -1) for o in ("old first", "new first") if f"{m}|{k}|{o}" in A for p in A[f"{m}|{k}|{o}"]["p"]]
        if v: E[k.split("|")[0], c["new"], c["old"]] = sum(v) / len(v)
    n = 0
    for k, c in C.items():
        if (e := E.get((k.split("|")[0], c["new"], c["old"]))) is not None: c["easy"] = e; n += 1
    json.dump(C, open(f"{NB}/cache/comp_{m}{BASE}e.json", "w")); print(f"{m}: easier calls judged for {n} of {len(C)} comparisons")
os.environ.update(TAG=BASE + "e", OPENBLAS_NUM_THREADS="1"); sys.argv = ["x"]; sys.path.insert(0, NB); from score89 import *
def pairs(m, k, own=None, clean=False):
    """(signal, is the other result right) for the comparisons with exactly one right result that were asked again on easier calls."""
    out = []
    for key, c in C[m].items():
        t = key.split("|")[0]
        if c.get("easy") is None or (own is not None and c["own"] != own) or (clean and t in BE) or (s := signal(c, k)) is None: continue
        if m == "test":
            if t not in READ: continue
            a, b = c["new"] in OK[t], c["old"] in OK[t]
        else: r = V.K(L[m][t]["ref"]); a, b = c["new"] == r, c["old"] == r
        if a != b: out.append((s, a))
    return out
def auc(x): a, b = [s for s, y in x if y], [s for s, y in x if not y]; return (sum((p > q) + (p == q) / 2 for p in a for q in b) / (len(a) * len(b)) if a and b else float("nan")), len(a), len(b)
for name, m, own, clean in (("reading list (exact)", "test", False, False), ("style (exact)", "style", None, False), ("orig (short)", "orig", None, False), ("orig without rule tasks", "orig", None, True)):
    if m in C: print(f"{name:26}", "  ".join(f"{k} {auc(pairs(m, k, own, clean))[0]:.3f}" for k in ("J", "JE", "JJ", "P", "R", "T")), "  right others / right answers", auc(pairs(m, "J", own, clean))[1:], " right side: J", round(sum((s > 0) == y for s, y in pairs(m, "J", own, clean)) / max(1, len(pairs(m, "J", own, clean))), 3), "JE", round(sum((s > 0) == y for s, y in pairs(m, "JE", own, clean)) / max(1, len(pairs(m, "JE", own, clean))), 3), flush=True)
