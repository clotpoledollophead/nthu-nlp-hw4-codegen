"""E213: general vote settings on the original descriptions. Test: how many of the 600 answers equal V85's (V85's answers are the best known ones, not gold labels). Validation: right
answers on the 128 labelled tasks. Usage: schemes213.py. Written with Claude."""
import csv, json, sys
from collections import Counter
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; csv.field_size_limit(10**9)
num = lambda v: float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else [num(x) for x in v] if isinstance(v, list) else {k: num(x) for k, x in v.items()} if isinstance(v, dict) else v
K = lambda o: json.dumps(num(o), sort_keys=True); V85 = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(O / "submission-v85.csv"))}
TEST = {t: m for t, m in json.load(open(H / "pool_orig.json")).items() if t in V85}
raw = json.load(open(O / "v77/pool_val.json")); REF = json.load(open(O / "e209/ref.json")); un = lambda k: json.loads(k) if isinstance(k, str) and k else (k or [])
VAL = {t: dict(c7=[un(x[0]) for x in m["c7"]], q3=[un(x[0]) for x in m["q3"]], q3first=[un(x[0]) for x in m.get("q3raw", m["q3"])], q35=[un(x[0]) for x in m["q35"]]) for t, m in raw.items() if t in REF}
ref = {t: un(v) if isinstance(v, str) else v for t, v in REF.items() if t in VAL}
def struct(v):
    if v is None or isinstance(v, (str, dict)): return None
    if isinstance(v, bool): return "bool"
    if isinstance(v, (int, float)): return "number"
    p = [struct(x) for x in v]; return None if None in p else p
none = lambda o: all(x is None for x in o)
def vote(outs, w):
    s, f = Counter(), {}
    for i, (o, x) in enumerate(zip(outs, w)):
        if o: k = K(o); s[k] += x; f.setdefault(k, i)
    if not s: return None
    keep = [k for k in s if not none(json.loads(k))] or list(s); return f[max(keep, key=lambda k: (s[k], -f[k]))]
def answer(m, w3=10, w35=10, gate="form", agree=7, extra=None, wx=10):
    c, q, x = m["c7"], m["q3"], m["q35"]; outs = c + q + x; w = [1] * len(c) + [w3] * len(q) + [w35] * len(x); n = len(c) + len(q)
    if gate == "form":
        lead = vote(outs[:n], w[:n]); form = [struct(v) for v in outs[lead]] if lead is not None else [None]
        outs = [o if i < n or (None not in form and [struct(v) for v in o] == form) else [] for i, o in enumerate(outs)]
    elif gate == "none": outs = outs[:n]; w = w[:n]
    k = vote(outs, w); a = outs[k] if k is not None else []
    if agree:
        c = Counter(K(o) for o in m["q3first"] + x if o and not none(o))
        if c and c.most_common(1)[0][1] >= agree: a = json.loads(c.most_common(1)[0][0])
    return a
def score(**kw):
    d = [t for t in TEST if t != "MBPP/838" and K(answer(TEST[t], **kw)) != K(V85[t])]; v = [t for t in VAL if K(answer(VAL[t], **kw)) != K(ref[t])]; return d, v
if __name__ == "__main__":
    print(len(TEST), "test,", len(VAL), "labelled")
    for name, kw in {"V85's vote": {}, "no agreement rule": dict(agree=0), "Q3.5 everywhere": dict(gate="all"), "agree 6": dict(agree=6), "agree 5": dict(agree=5), "Q3.5 everywhere, agree 6": dict(gate="all", agree=6), "w3=5": dict(w3=5), "w3=5, Q3.5 everywhere": dict(w3=5, gate="all"),
                     "w 5/5 everywhere": dict(w3=5, w35=5, gate="all"), "w 7/7 everywhere": dict(w3=7, w35=7, gate="all"), "w 3/3 everywhere": dict(w3=3, w35=3, gate="all"), "w 5/5": dict(w3=5, w35=5), "w 7/7": dict(w3=7, w35=7), "w 3/3": dict(w3=3, w35=3), "w 5/10 everywhere": dict(w3=5, w35=10, gate="all")}.items():
        d, v = score(**kw); print(f"{name:28s} equal to V85 {600 - len(d)} | labelled right {len(VAL) - len(v)} | different: {' '.join(t[5:] for t in d)}")
