"""A free submission: which complete versions with a slightly different general rule for the short descriptions exist, how do they do on the labelled and practice tasks, and how many test answers do they change against version 101?
Rules: plain sum of the log-odds (no demand that every kind agrees) at several thresholds, plain evidence P6 / P9 / P3; and 'clear winner of the forms with solved tasks, judge not sure against it'. Generative AI usage: written with help from Claude."""
import csv, json, math, os, sys
HF = os.path.dirname(os.path.abspath(__file__)); OF = os.path.dirname(HF); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{OF}/v89nb"); csv.field_size_limit(10**9)
from score89 import BE, V, signal, lo, SAME
LABF = json.load(open(f"{OF}/v89nb/cache/lab89.json")); OWNF = json.load(open(f"{OF}/v89nb/own89.json")); KEEPF = set(json.load(open(f"{OF}/e308/kept308_form.json"))) - {f"MBPP/{x}" for x in "143 159 452 857 838".split()}; KF = lambda v: V.K(json.loads(v) if isinstance(v, str) else v)
SUBF = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(f"{OF}/submission-v101.csv"))}
def load(m, tag): return {k: c for k, c in json.load(open(f"{OF}/v89nb/cache/comp_{m}{tag}.json")).items() if (m != "short2" or k.split("|")[0] in KEEPF) and (m != "test" or OWNF[k.split("|")[0]])}
P3 = {m: load(m, "_bP3") for m in ("orig", "short2", "test")}
def total(c, kinds):
    s = [signal(c, x) for x in kinds]; p = signal(c, "P")
    if p is None or s[0] is None: return None
    got = [v for v in s if v is not None]; return (lo(p) + SAME * sum(map(lo, got))) * (1 + len(got)) / (1 + SAME * len(got)), p, s
def changes(D, rule):
    best = {}
    for k, c in D.items():
        x = total(c, ("J", "T"))
        if x is None: continue
        e, p, s = x
        if rule(e, p, s, c) and e > best.get(k.split("|")[0], (-99,))[0]: best[k.split("|")[0]] = (e, c)
    return {t: c for t, (e, c) in best.items()}
now = lambda e, p, s, c: p > 0 and all(v is not None and v > 0 for v in s) and e >= math.log(3)
RULES = {"present rule": now, **{f"sum only {n}:1": (lambda e, p, s, c, n=n: now(e, p, s, c) or e >= math.log(n)) for n in (3, 6, 10)}}
for name, tag in (("P6", ("_v101", "_v101", "_ek")), ("P9", ("_bP9",) * 3)):
    D = {"test": load("test", tag[0]), "orig": load("orig", tag[1]), "short2": load("short2", tag[2])}
    for rn, rule in RULES.items():
        out = []
        for m in ("orig", "short2"):
            r = [0, 0, 0]
            for t, c in changes(D[m], rule).items():
                if m == "orig" and t in BE: continue
                ref = KF(LABF[m][t]["ref"]); r[0 if KF(c["new"]) == ref else 1 if KF(c["old"]) == ref else 2] += 1
            out.append(r)
        d = {t: c for t, c in changes(D["test"], rule).items() if KF(c["new"]) != KF(SUBF[t])}; print(f"{name} {rn:14} labelled {out[0]} practice {out[1]} (right, wrong, neither) | test answers that differ from version 101: {len(d)}", " ".join(sorted((t[5:] for t in d), key=int)))
for g in (0.3, 0.4, 0.5):
    for j in (-0.5, -0.75):
        rule = lambda e, p, s, c: p >= g and s[0] > j; out = []
        for m in ("orig", "short2"):
            r = [0, 0, 0]
            for t, c in changes(P3[m], rule).items():
                if m == "orig" and t in BE: continue
                ref = KF(LABF[m][t]["ref"]); r[0 if KF(c["new"]) == ref else 1 if KF(c["old"]) == ref else 2] += 1
            out.append(r)
        d = {t for t, c in changes(P3["test"], rule).items() if KF(c["new"]) != KF(SUBF[t])}; print(f"clear winner >= {g}, J > {j}: labelled {out[0]} practice {out[1]} | test: {len(d)}", " ".join(sorted((t[5:] for t in d), key=int)))
