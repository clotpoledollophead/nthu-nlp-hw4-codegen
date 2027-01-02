"""E368 / E337: how good are the programs of a plain form on the labelled short descriptions (train/dev, their own sentences)? Mean share of right programs, number of tasks whose most frequent result is right, tasks with at least a tenth right programs; the same for the mean over several forms.
Also the differences new minus old result for the comparisons in which the present completions (P) are strong but the judge disagrees. Usage: share368.py NAME=FILE [NAME=FILE ...] (FILE: complete programs, ids MODE|TASK or raw|MODE|TASK). Written with Claude."""
import json, os, subprocess, sys
from collections import Counter, defaultdict
ONE = sys.argv[2:] if sys.argv[1] == "--keys" else None; SPEC = {} if ONE else dict(a.split("=") for a in sys.argv[1:]); sys.argv = ["x"]; os.environ.setdefault("TAG", "_nmwtl"); O = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, f"{O}/v89nb")
from score89 import *
sys.path[:0] = [f"{O}/{x}" for x in ("e241", "e213", "e221", "e216")]; cwd = os.getcwd(); os.chdir(f"{O}/e244"); from common213 import ROW, g; from imports241 import add_imports; os.chdir(cwd)
import re
cut = lambda x: add_imports(re.split(r"\n(?:# (?:Task|Function|Call):|```)", x)[0].strip("\n"))
def load(path):
    D = {}
    for r in map(json.loads, open(f"{O}/{path}")):
        a = r["id"].split("|")[-2:]
        if a[0] == "orig" and a[1] in L["orig"]: D[a[1]] = [cut(x) for x in r["texts"]]
    return D
def key(o):
    try: return V.K(o) if o and not V.none(o) else None
    except (OverflowError, ValueError): return None
HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(f"{HERE}/keys", exist_ok=True); store = lambda name, path: f"{HERE}/keys/{name}_{os.path.getsize(f'{O}/{path}')}.json"  # results of one form, kept: every program runs once
if ONE:
    D = load(ONE[1]); jobs = sorted({(t, c) for t, X in D.items() for c in X}); K = dict(zip(jobs, map(key, g["sandbox_pool"].map(lambda j: g["collect_outputs"](ROW[j[0]], j[1]) if j[1] else None, jobs)))); f = store(*ONE)
    json.dump({t: [K[t, c] for c in X] for t, X in D.items()}, open(f + ".new", "w")); os.replace(f + ".new", f); raise SystemExit
FILES = {"plain": "e233/raw_7b.jsonl", **SPEC}; run = [subprocess.Popen([sys.executable, "-W", "ignore", os.path.abspath(__file__), "--keys", n, f], stdout=subprocess.DEVNULL) for n, f in FILES.items() if not os.path.exists(store(n, f))]; assert all(p.wait() == 0 for p in run)
FORMS = {n: json.load(open(store(n, f))) for n, f in FILES.items()}
ref = {t: V.K(x["ref"]) for t, x in L["orig"].items()}; dis = {k.split("|")[0] for k in C["orig"]}
SH = {f: {t: {k: n / len(X) for k, n in Counter(X).items() if k} for t, X in D.items()} for f, D in FORMS.items()}
common = set.intersection(*(set(D) for D in SH.values())); names = list(SH)
mix = {**SH, **({"mean of all": {t: {k: sum(SH[f][t].get(k, 0) for f in names) / len(names) for k in set().union(*(SH[f][t] for f in names))} for t in common}} if len(names) > 1 else {}), **{f"plain+{f}": {t: {k: (SH["plain"][t].get(k, 0) + SH[f][t].get(k, 0)) / 2 for k in set(SH["plain"][t]) | set(SH[f][t])} for t in common} for f in names[1:]}}
print(len(common), "labelled tasks in all forms,", len(common & dis), "of them disputed")
for f, D in mix.items():
    r = {}
    for name, S in (("all", common), ("disputed", common & dis), ("disputed, no rule task", {t for t in common & dis if t not in BE})): r[name] = f"{sum(D[t].get(ref[t], 0) for t in S) / len(S):.3f} share, {sum(bool(D[t]) and max(D[t], key=D[t].get) == ref[t] for t in S)}/{len(S)} most frequent, {sum(D[t].get(ref[t], 0) >= .1 for t in S)} with a tenth"
    print(f"{f:14}", " | ".join(f"{a}: {b}" for a, b in r.items()))
print("comparisons with P >= 0.4 and J < 0:")
for k, c in sorted(C["orig"].items(), key=lambda x: int(x[0].split("/")[1].split("|")[0])):
    t = k.split("|")[0]; P, J = signal(c, "P"), signal(c, "J")
    if t not in common or P is None or J is None or not (P >= .4 and J < 0): continue
    n, o = V.K(json.loads(c["new"])), V.K(json.loads(c["old"])); print(f"  {k:12} {'new right' if n == ref[t] else 'old right' if o == ref[t] else 'neither  '} J {J:+.2f}", " ".join(f"{f} {SH[f][t].get(n, 0) - SH[f][t].get(o, 0):+.2f}" for f in names))
