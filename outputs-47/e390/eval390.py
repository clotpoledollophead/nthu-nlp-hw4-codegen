"""E390: results of the exhaustive-search programs. For every description with steps: how many of the eight programs return which result, against the known one (test: version 97's answer, which the blind reading and own exhaustive counts found right for all of them but 838, where the count gives [1, 2, 0];
labelled tasks: the reference). Used only to judge the method. Then the two uses that were fixed before the run: (A) agreement, at least 7 of 8 programs with the same result, takes this result; (B) one more kind of evidence, share of the programs, weight 0.54 like all evidence of Qwen3.5-9B,
in the first decision of version 97 (threshold log 3, highest sum). Usage: eval390.py [OUT_SEARCH.jsonl]. Written with Claude."""
import csv, json, math, os, sys
from collections import Counter, defaultdict
ARG = sys.argv[1:]; HERE = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(HERE); os.environ["TAG"] = "_su"; sys.argv = ["x"]; sys.path.insert(0, f"{O}/v89nb")
from score89 import *
sys.path[:0] = [f"{O}/{x}" for x in ("e213", "e221")]; os.chdir(f"{O}/e244"); from common213 import *
f = ARG[0] if ARG else f"{HERE}/out_search.jsonl"; R = {r["id"]: r for r in map(json.loads, open(f))}; V97 = read(f"{O}/submission-v97.csv"); D = {m: json.load(open(f"{O}/v89nb/cache/comp_{m}_su.json")) for m in ("test", "style")}
truth = lambda i: V.K([1, 2, 0]) if i == "test|MBPP/838" else V.K(V97[i.split("|")[1]]) if i.startswith("test") else V.K(json.load(open(f"{O}/v89nb/cache/lab89.json"))["style"][i.split("|")[1]]["ref"])
def run(it):
    t, x = it
    try: c = g["clean_code"](x, ROW[t]); o = g["collect_outputs"](ROW[t], c) if c else []; return V.K(o) if o and not V.none(o) else None
    except Exception: return None
items = [(i, x) for i, r in R.items() for x in r["texts"]]; N = defaultdict(list)
for (i, _), o in zip(items, g["sandbox_pool"].map(run, [(i.split("|")[1], x) for i, x in items])): N[i].append(o)
fires = right = 0; short = lambda k: "no result" if k is None else k[:70]; disputed = lambda i: any(k.split("|")[0] == i.split("|")[1] for k in D[i.split("|")[0]])
for i, o in N.items():
    c = Counter(o); T = truth(i); top = max((k for k in c if k), key=lambda k: c[k], default=None); a = top is not None and c[top] >= 7; fires += a; right += a and top == T
    print(f"{i:16} {'disputed' if disputed(i) else 'agreed  '} right {c.get(T, 0)}/8 | cut {sum(R[i]['cut'])} | {'AGREEMENT ' + ('right' if top == T else 'WRONG') if a else 'no agreement   '} | " + "; ".join(f"{n}x {'*' if k == T else ''}{short(k)}" for k, n in c.most_common(4)))
print(f"use A: at least 7 of 8 programs agree in {fires} tasks, right in {right}")
def decide(i, use):
    m, t = i.split("|"); best = (math.log(3), None); C_ = [(k, c) for k, c in D[m].items() if k.split("|")[0] == t]
    if not C_: return None
    share = Counter(N[i]); old = V.K(json.loads(C_[0][1]["old"]))
    if use == "A" and (top := max((k for k in share if k), key=lambda k: share[k], default=None)) and share[top] >= 7: return top
    for k, c in C_:
        if c["evidence"] is None: continue
        e = c["evidence"] + (.54 * lo((share.get(V.K(json.loads(c["new"])), 0) - share.get(old, 0)) / 8) if use == "B" else 0)
        if e >= best[0]: best = (e, V.K(json.loads(c["new"])))
    return best[1] or old
for use in ("now", "A", "B"):
    r = {i: decide(i, use) for i in N if disputed(i)}; print(use, "right in", sum(r[i] == truth(i) for i in r), "of", len(r), "disputed tasks with steps", "| wrong:", " ".join(i for i in r if r[i] != truth(i)))
