"""How often is the result right that Coder-7B's plain programs clearly prefer (P >= limit) although the quick comparison is against it? Practice set and labelled descriptions in both wordings; then the test tasks with such a result. One form of P for the exact wording, the mean of six for the short one, as in version 99. Usage: strong.py. Written with Claude."""
import json, os, sys; H9 = os.path.dirname(os.path.abspath(__file__)); O9 = os.path.dirname(H9); os.environ["TAG"] = "_v99"; sys.argv = ["x"]; sys.path.insert(0, f"{O9}/v89nb")
from score89 import *
KEPT = set(json.load(open(f"{O9}/e308/kept308_form.json"))); DROP = {f"MBPP/{x}" for x in "143 159 452 857 838".split()}; COMP = {"orig": "_v99", "style": "_v99", "short2": "_c4", "test": "_v99"}; T9 = {r["task_id"]: r for r in map(json.loads, open(f"{O9}/../data/test.jsonl"))}; f9 = lambda x: "  -  " if x is None else f"{x:+.2f}"; SHORT_REF = None
CC = {m: json.load(open(f"{O9}/v89nb/cache/comp_{m}{t}.json")) for m, t in COMP.items()}; practice = read(f"{O9}/submission-v89.csv")
def label(m, t, c):
    ref = V.K(practice[t]) if m == "short2" else V.K(L[m][t]["ref"]); a, b = V.K(json.loads(c["new"])) == ref, V.K(json.loads(c["old"])) == ref; return "right" if a else "wrong" if b else "neither"
for lim in (.4, .6, .8):
    for m in ("short2", "orig", "style"):
        X = [(k.split("|")[0], c) for k, c in CC[m].items() if c["plain"] >= lim and (signal(c, "J") or 0) <= 0 and (m != "short2" or (k.split("|")[0] in KEPT and k.split("|")[0] not in DROP))]; y = [label(m, t, c) for t, c in X]; print(f"P >= {lim} and J <= 0, {m:6}: right {y.count('right')} wrong {y.count('wrong')} neither {y.count('neither')} |", " ".join(f"{t[5:]}{'+' if q == 'right' else '-' if q == 'wrong' else '?'}{'(rule task)' if m != 'short2' and t in BE else ''}" for (t, c), q in zip(X, y)))
for k, c in sorted(CC["test"].items(), key=lambda x: -x[1]["plain"]):
    t = k.split("|")[0]
    if c["plain"] >= .4 and (signal(c, "J") or 0) <= 0: th = [x for v in c["think"].values() for x in v]; print(f"{t[5:]:>4} {'short' if c['own'] else 'exact'} P {f9(c['plain'])} J {f9(signal(c, 'J'))} R {f9(c['reverse'])} T {f9(sum(th) / len(th)) if th else '-'} | {T9[t]['prompt'].split(chr(10))[0][17:105]} | new {c['new'][:50]} | now {c['old'][:50]}")
