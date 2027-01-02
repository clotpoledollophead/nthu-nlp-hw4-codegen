"""E395, pilot with saved answers only: Qwen3.5-9B saw all results of a task at once (thinking, 4 orders; E214 / E221) and chose one. L = share of the choices for the other result minus share for the present one.
How well does L separate right from wrong comparisons of version 98, alone and next to its own evidence? Labelled tasks (orig, style) and the 24 known test tasks. Written with Claude."""
import csv, json, math, os, re, sys; from collections import Counter, defaultdict; HP = os.path.dirname(os.path.abspath(__file__)); OP = os.path.dirname(HP); sys.argv = ["x"]; os.environ["TAG"] = "_v98"; sys.path.insert(0, f"{OP}/v89nb"); csv.field_size_limit(10 ** 9)
from score89 import *
L_ = json.load(open(f"{OP}/v89nb/cache/lab89.json")); V80_ = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(f"{OP}/submission-v80.csv"))}
def picks(answers, options):
    Q = json.load(open(f"{OP}/{options}")); P = defaultdict(list); bad = 0
    for r in map(json.loads, open(f"{OP}/{answers}")):
        _, t, k = r["id"].split("|"); m = re.findall(r"[Aa]nswer:?\**:?\s*\**\s*(?:Option\s*)?\(?([A-F])\b", r["texts"][0])
        if not m or ord(m[-1]) - 65 >= len(Q[t]["orders"][int(k)]): bad += 1; continue
        P[t].append(V.K(Q[t]["options"][Q[t]["orders"][int(k)][ord(m[-1]) - 65]]))
    return P, {t: [V.K(o) for o in q["options"]] for t, q in Q.items()}, bad
SETS = {"orig": ("e221/kb_q35.jsonl", "e221/kb.jsonl.options.json"), "style": ("e214/vb_q35.jsonl", "e214/vb.jsonl.options.json"), "test": ("e214/k_q35.jsonl", "e214/k.jsonl.options.json")}
def auc(R): p, q = [s for y, s in R if y], [s for y, s in R if not y]; return sum((a > b) + .5 * (a == b) for a in p for b in q) / (len(p) * len(q)) if p and q else float("nan")
LO = lambda x: 0 if x is None else lo(x)
for m, (a, o) in SETS.items():
    P, Q, bad = picks(a, o); comp = json.load(open(f"{OP}/v89nb/cache/comp_{m}_v98.json")); R, miss = [], 0
    for k, c in comp.items():
        t = k.split("|")[0]
        if t not in P: continue
        ref = V.K(L_[m][t]["ref"]) if m != "test" else V.K(V80_[t]); x, y = V.K(json.loads(c["new"])), V.K(json.loads(c["old"]))
        if (x == ref) == (y == ref): continue
        if x not in Q[t] or y not in Q[t]: miss += 1; continue
        n = len(P[t]); L1 = (P[t].count(x) - P[t].count(y)) / n; R.append((t, x == ref, L1, signal(c, "J"), signal(c, "P"), signal(c, "T"), signal(c, "R")))
    print(f"== {m}: {len(P)} tasks with choices, {bad} unreadable; comparisons with one right result {len(R)} ({sum(r[1] for r in R)} where the other one is right), {miss} without choices because a result came later")
    print("   separation: L", round(auc([(r[1], r[2]) for r in R]), 3), "| J", round(auc([(r[1], r[3] or 0) for r in R]), 3), "| P", round(auc([(r[1], r[4] or 0) for r in R]), 3))
    base = lambda r: LO(r[4]) + SAME * (LO(r[3]) + LO(r[5]) + LO(r[6]))
    for w in (0, .3, .54, 1): print(f"   sum of version 98's evidence + {w} x L: {auc([(r[1], base(r) + w * LO(max(-.96, min(.96, r[2])))) for r in R]):.3f}", end=" |")
    print(); print("   other result right:", " ".join(f"{r[0][5:]}(L{r[2]:+.2f} J{r[3] or 0:+.2f} P{r[4] or 0:+.2f} sum{base(r):+.1f})" for r in sorted(R, key=lambda r: int(r[0][5:])) if r[1])); print("   present result right, L > 0:", " ".join(f"{r[0][5:]}(L{r[2]:+.2f} J{r[3] or 0:+.2f} P{r[4] or 0:+.2f} sum{base(r):+.1f})" for r in R if not r[1] and r[2] > 0))
