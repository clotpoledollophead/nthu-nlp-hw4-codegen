"""E251: how many labelled tasks (short wording) does Coder-7B get right with each kind of description? Majority of 40 programs, also the share of right programs; + / - against "base". For the test's own-wording
tasks: agreement with V85 on the affected ones (information only). Usage: eval251.py SOLVED.jsonl [SOLVED.jsonl ...]. Written with Claude."""
import os, sys; F1 = [os.path.abspath(p) for p in sys.argv[1:]]; sys.argv = sys.argv[:1]; H1 = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(H1, "../e221")); sys.path[:0] = [os.getcwd(), "../e216", "../e213"]
from common213 import *
import schemes213 as V
from collections import Counter
REF = {t: V.K(json.loads(v) if isinstance(v, str) else v) for t, v in json.load(open(O / "e209/ref.json")).items()}; store = Path(H1) / "outs251.json"; D = json.load(open(store)) if store.exists() else {}; jobs = []
for p in F1:
    for r in map(json.loads, open(p)):
        if r["id"] not in D: jobs.append((r["id"], r["id"].split("|")[2], r["texts"]))
for (k, t, _), o in zip(jobs, g["sandbox_pool"].map(lambda j: [g["collect_outputs"](ROW[j[1]], c) if (c := g["clean_code"](x, ROW[j[1]])) else [] for x in j[2]], jobs)): D[k] = o
json.dump(D, open(store, "w")); S = {}
for k, o in D.items(): n, tag, t, j = k.split("|"); S.setdefault((n, tag), {}).setdefault(t, []).extend(o)
def maj(L): c = Counter(V.K(o) for o in L if o and not V.none(o)); return c.most_common(1)[0][0] if c else None
base = S.get(("base", "orig")); num = lambda L: " ".join(sorted((t[5:] for t in L), key=int)) or "-"
for (n, tag), T in S.items():
    if tag == "orig":
        ok = {t for t in T if maj(T[t]) == REF[t]}; b = {t for t in base if maj(base[t]) == REF[t] and t in T}; sh = sum(sum(V.K(o) == REF[t] for o in T[t] if o) / len(T[t]) for t in T) / len(T); any_ = sum(any(o and V.K(o) == REF[t] for o in T[t]) for t in T)
        print(f"{n:12s} {len(T)} tasks: majority right {len(ok)} (short wording {len(b)}), right programs {sh:.1%}, at least one right {any_} | better {num(ok - b)} | worse {num(b - ok)}")
    else: aff = [t for t in KNOWN if t in T]; print(f"{n:12s} test, own wording: like V85 on {sum(maj(T[t]) == V.K(V.V85[t]) for t in aff)} of {len(aff)} affected tasks: {num(t for t in aff if maj(T[t]) == V.K(V.V85[t]))}")
