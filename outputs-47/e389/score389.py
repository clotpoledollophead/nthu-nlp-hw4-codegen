"""E389: how well the shares of Coder-7B's plain completions separate two results under other settings (temperature, number of examples). Runs every program once in the notebook's sandbox, stores the shares (shares389.json) and the differences new minus old
for every comparison (v89nb/cache/comp_MODE_wSETTING.json, field ps, as choose369.py joins them). Prints the share of right programs, the tasks whose most frequent result is right and the separation (area under the curve), for the present setting ("now") and every other one, with a bootstrap over tasks
of the difference to the present one. Practice tasks with a doubtful label (DROP) are left out. Usage: score389.py SETTING [SETTING ...]. Written with Claude."""
import json, os, re, sys
from collections import Counter
import numpy as np
NAMES = sys.argv[1:]; HERE = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(HERE); os.environ["TAG"] = "_s8"; sys.argv = ["x"]; sys.path.insert(0, f"{O}/v89nb")
from score89 import *
sys.path[:0] = [f"{O}/{x}" for x in ("e241", "e213", "e221", "e216")]; os.chdir(f"{O}/e244"); from common213 import ROW, g; from imports241 import add_imports
MODES = ("short2", "orig", "style"); C = {m: json.load(open(f"{O}/v89nb/cache/comp_{m}_s8.json")) for m in MODES}; KEEP = set(json.load(open(f"{O}/e308/kept308_form.json"))); DROP = {f"MBPP/{x}" for x in "143 159 452 857 838".split()}
cut = lambda x: add_imports(re.split(r"\n(?:# (?:Task|Function|Call):|\x60{3})", x)[0].strip("\n"))
def key(o):
    try: return V.K(o) if o and not V.none(o) else None
    except (OverflowError, ValueError): return None
store = f"{HERE}/shares389.json"; SH = json.load(open(store)) if os.path.exists(store) else {}
new = {n: {r["id"].split("|", 1)[1]: [cut(x) for x in r["texts"]] for r in map(json.loads, open(f"{HERE}/raw_{n}.jsonl"))} for n in NAMES if n not in SH}
if new:
    jobs = sorted({(i.split("|")[1], c) for D in new.values() for i, X in D.items() for c in X}); print(len(jobs), "different programs", flush=True)
    K = dict(zip(jobs, map(key, g["sandbox_pool"].map(lambda j: g["collect_outputs"](ROW[j[0]], j[1]) if j[1] else None, jobs))))
    for n, D in new.items(): SH[n] = {i: {k: c / len(X) for k, c in Counter(K[i.split("|")[1], x] for x in X).items() if k} for i, X in D.items()}
    json.dump(SH, open(store + ".new", "w")); os.replace(store + ".new", store)
for n in NAMES:
    for m in MODES:
        out = {}
        for k, c in C[m].items():
            s = SH[n].get(f"{m}|{k.split('|')[0]}")
            if s is not None: out[k] = {"new": c["new"], "old": c["old"], "ps": s.get(V.K(json.loads(c["new"])), 0) - s.get(V.K(json.loads(c["old"])), 0)}
        json.dump(out, open(f"{O}/v89nb/cache/comp_{m}_w{n}.json", "w"))
def rows(m, n):
    R = []
    for k, c in C[m].items():
        t = k.split("|")[0]
        if f"{m}|{t}" not in SH[NAMES[0]] or (m == "short2" and (t not in KEEP or t in DROP)) or (m == "orig" and t in BE): continue
        ref = V.K(L[m][t]["ref"]); a, b = V.K(json.loads(c["new"])), V.K(json.loads(c["old"]))
        if (a == ref) != (b == ref): R.append((t, a == ref, c["plain"] if n == "now" else SH[n][f"{m}|{t}"].get(a, 0) - SH[n][f"{m}|{t}"].get(b, 0)))
    return R
def auc(R): p, q = np.array([s for _, y, s in R if y]), np.array([s for _, y, s in R if not y]); d = p[:, None] - q[None]; return ((d > 1e-9) + .5 * (abs(d) <= 1e-9)).mean() if len(p) and len(q) else np.nan
DATA = {(m, n): rows(m, n) for m in MODES for n in ["now", *NAMES]}; DATA |= {("both short", n): DATA["short2", n] + DATA["orig", n] for n in ["now", *NAMES]}
rng = np.random.RandomState(0)
def boot(m, n):
    A, B = DATA[m, "now"], DATA[m, n]; T = sorted({r[0] for r in A}); by = {t: [i for i, r in enumerate(A) if r[0] == t] for t in T}; d = []
    for _ in range(400): idx = [i for t in rng.choice(T, len(T)) for i in by[t]]; d.append(auc([B[i] for i in idx]) - auc([A[i] for i in idx]))
    return np.nanstd(d)
print("separation (right comparisons, wrong ones):", {m: (sum(r[1] for r in DATA[m, "now"]), sum(not r[1] for r in DATA[m, "now"])) for m in (*MODES, "both short")})
for n in ["now", *NAMES]: print(f"{n:5}", " | ".join(f"{m} {auc(DATA[m, n]):.3f}" + ("" if n == "now" else f" ({auc(DATA[m, n]) - auc(DATA[m, 'now']):+.3f} +- {boot(m, n):.3f})") for m in (*MODES, "both short")), flush=True)
print("share of right programs, tasks whose most frequent result is right, tasks with at least a tenth right programs:")
for n in NAMES:
    r = []
    for m in MODES:
        T = [i.split("|")[1] for i in SH[n] if i.split("|")[0] == m and (m != "short2" or i.split("|")[1] not in DROP)]; ref = {t: V.K(L[m][t]["ref"]) for t in T}; S = {t: SH[n][f"{m}|{t}"] for t in T}
        r.append(f"{m} {np.mean([S[t].get(ref[t], 0) for t in T]):.3f}, {sum(bool(S[t]) and max(S[t], key=S[t].get) == ref[t] for t in T)}/{len(T)}, {sum(S[t].get(ref[t], 0) >= .1 for t in T)}")
    print(f"{n:5}", " | ".join(r))
