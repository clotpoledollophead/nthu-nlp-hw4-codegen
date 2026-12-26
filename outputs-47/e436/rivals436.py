"""E436/E437: results that the new forms (same style, Chinese) give often but that were never compared with the present answer. The rule is the one of E429: the mean share of a group is at least 0.10 or larger than the share of the present answer, at most two results per task. Counts for the labelled and the practice tasks how often such a result is right. Usage: rivals436.py. Written with help from Claude."""
import csv, json, os, sys
HR = os.path.dirname(os.path.abspath(__file__)); OR = os.path.dirname(HR); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{OR}/v89nb"); csv.field_size_limit(10**9)
from score89 import BE, V
LABR = json.load(open(f"{OR}/v89nb/cache/lab89.json")); OWNR = json.load(open(f"{OR}/v89nb/own89.json")); KR = lambda v: V.K(json.loads(v) if isinstance(v, str) else v); KEEPR = set(json.load(open(f"{OR}/e308/kept308_form.json"))) - {f"MBPP/{x}" for x in "143 159 452 857 838".split()}
SUBR = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(f"{OR}/submission-v101.csv"))}
G = {"near": [f"e426/shares_{f}.json" for f in ("header", "page", "middle")], "same": [f"e436/shares_same_{f}.json" for f in ("header", "page")], "zh": [f"e437/shares_zh_{f}.json" for f in ("header", "page")]}; G = {g: [json.load(open(f"{OR}/{f}")) for f in F] for g, F in G.items()}
def mean(g, i):
    M = {}
    for s in G[g]:
        for r, x in s.get(i, {}).items(): M[r] = M.get(r, 0) + x / len(G[g])
    return M
for m in ("orig", "short2", "test"):
    done = {}
    for tag in ({"test": "_n1", "orig": "_n1", "short2": "_n1"}[m], {"test": "_v101", "orig": "_v101", "short2": "_ek"}[m]):
        for k, c in json.load(open(f"{OR}/v89nb/cache/comp_{m}{tag}.json")).items(): done.setdefault(k.split("|")[0], {KR(c["old"])}).add(KR(c["new"]))
    T = [t for t in (LABR[m] if m != "test" else OWNR) if m == "orig" or m == "short2" and t in KEEPR or m == "test" and OWNR[t]]; found = []
    for t in sorted(T, key=lambda t: int(t[5:])):
        a = SUBR[t] if m == "test" else LABR[m][t]["answer"]; now = KR(a) if a else None; ref = None if m == "test" else KR(LABR[m][t]["ref"]); old = done.get(t, {now}) | {now}
        for g in ("same", "zh"):
            M = mean(g, f"{m}|{t}"); new = [(x, r) for r, x in M.items() if r not in old and (x >= 0.10 or x > M.get(now, 0))]
            for x, r in sorted(new, reverse=True)[:2]: found.append((t, g, round(x, 2), round(M.get(now, 0), 2), "" if m == "test" else "RIGHT" if r == ref else "now right" if now == ref else "both wrong", r[:80], str(now)[:60], "rule task" if m == "orig" and t in BE else ""))
    print(f"== {m}: {len(T)} tasks, {len({x[0] for x in found})} tasks with a new result")
    for x in found: print("  ", *x[:5], "|", x[5], "| now", x[6], x[7]) if m == "test" or x[4] == "RIGHT" else None
    if m != "test": from collections import Counter; print("   ", dict(Counter(x[4] for x in {(x[0], x[5]): x for x in found}.values())))
