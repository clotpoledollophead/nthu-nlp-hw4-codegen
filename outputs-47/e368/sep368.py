"""E368/E370, rule 2: separation (area under the curve: does the other result get a higher value when it is the right one?) of the plain completions P, of every further form and of their means, on the filtered practice set and on the labelled tasks (all, and without the rule tasks).
Only comparisons in which exactly one of the two results is right. Usage: sep368.py FORM [FORM ...] (joins comp_MODE_wFORM.json, pool: _s2). Written with Claude."""
import itertools, json, os, sys
import numpy as np
FORMS = sys.argv[1:]; os.environ["TAG"] = "_s8"; sys.argv = ["x"]; HERE = os.path.dirname(os.path.abspath(__file__)); O47 = os.path.dirname(HERE); sys.path.insert(0, f"{O47}/v89nb")
from score89 import *
KEEP = set(json.load(open(f"{O47}/e308/kept308_form.json"))); JOIN = {"pool": "_s2"}; name = lambda k, c: (k.split("|")[0], c["new"], c["old"]); S = {}
for m in ("short2", "orig"):
    comp = {k: c for k, c in json.load(open(f"{O47}/v89nb/cache/comp_{m}_s8.json")).items() if m != "short2" or k.split("|")[0] in KEEP}; more = {f: {name(k, c): c.get("ps") for k, c in json.load(open(f"{O47}/v89nb/cache/comp_{m}{JOIN.get(f, '_w' + f)}.json")).items()} for f in FORMS}; rows = []
    for k, c in comp.items():
        t = k.split("|")[0]; ref = V.K(L[m][t]["ref"]); a, b = V.K(json.loads(c["new"])) == ref, V.K(json.loads(c["old"])) == ref; v = [signal(c, "P")] + [more[f].get(name(k, c)) for f in FORMS]
        if a != b and None not in v: rows.append((a, t in BE, t, v))
    S[m] = rows
def auc(rows, w): p = [np.dot(w, r[3]) for r in rows if r[0]]; q = [np.dot(w, r[3]) for r in rows if not r[0]]; return np.mean([(x > y + 1e-9) + .5 * (abs(x - y) <= 1e-9) for x in p for y in q]), len(p), len(q)
sets = {"practice": S["short2"], "orig, no rule tasks": [r for r in S["orig"] if not r[1]], "orig, all": S["orig"]}; n = len(FORMS) + 1; W = {"P": np.eye(n)[0], **{f: np.eye(n)[i + 1] for i, f in enumerate(FORMS)}, **{f"P+{f}": (np.eye(n)[0] + np.eye(n)[i + 1]) / 2 for i, f in enumerate(FORMS)}, "all": np.ones(n) / n}
base = {s: auc(r, W["P"])[0] for s, r in sets.items()}; print("comparisons (new right, old right):", {s: auc(r, W["P"])[1:] for s, r in sets.items()})
for f, w in W.items(): x = {s: auc(r, w)[0] for s, r in sets.items()}; d = [x[s] - base[s] for s in ("practice", "orig, no rule tasks")]; print(f"{f:10}", " | ".join(f"{s} {v:.3f} ({v - base[s]:+.3f})" for s, v in x.items()), "| rule 2:", "met" if np.mean(d) >= .02 and min(d) >= -.01 else "not met")
