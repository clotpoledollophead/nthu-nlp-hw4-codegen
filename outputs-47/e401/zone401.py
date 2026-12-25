"""E401, reading only: the new signals X and S (and the immediate verdicts J0, EP0 of E400) where the comparison J and the plain programs P disagree, next to the slower look T of E396. Written with Claude."""
import os, sys, json; HZ = os.path.dirname(os.path.abspath(__file__)); OZ = os.path.dirname(HZ); sys.argv = ["eval401.py", f"{HZ}/out401.jsonl"]; __file__ = f"{HZ}/eval401.py"; exec(compile(open(__file__).read().split("rng = np.random.default_rng(401); PASS")[0].split("if NULL:")[0], "eval401", "exec"), globals())
from collections import defaultdict
ONE = defaultdict(list)  # immediate verdicts (0 tokens) of E400
for l in open(f"{OZ}/e400/early_lab.jsonl"):
    r = json.loads(l); m, kd, f, k, o, n, p = r["id"]
    if p == 0: ONE[(kd, m, k)].append((r["p"]["b"] - r["p"]["a"]) * (1 if o == "old first" else -1))
KEYS = [(m, k) for m in ("short2", "orig") for t, k, y_, J, P, T, tot in rows(m) if k in one[m] and ("X", m, k) in SIG and ("S", m, k) in SIG]; assert len(KEYS) == len(y)
T9 = {}
for m in ("short2", "orig"):
    c9 = {(k.split("|")[0], c["new"], c["old"]): c for k, c in json.load(open(f"{OZ}/v89nb/cache/comp_{m}_dy.json")).items()}
    for m2, k in KEYS:
        if m2 == m: th = [x for v in c9.get((k.split("|")[0], D[m][k]["new"], D[m][k]["old"]), {}).get("think", {}).values() for x in v]; T9[(m, k)] = sum(th) / len(th) if th else None
mean_ = lambda v: sum(v) / len(v); V9 = {"J": raw(3), "P": raw(4), "X": raw(5), "S": raw(6), "J0": np.array([mean_(ONE[("J",) + k]) for k in KEYS]), "EP0": np.array([mean_(ONE[("EP",) + k]) for k in KEYS]), "T": np.array([np.nan if T9[k] is None else T9[k] for k in KEYS])}
V9["S+J0+EP0"] = (V9["S"] + V9["J0"] + V9["EP0"]) / 3; zones = {"P > 0 >= J": (V9["P"] > 0) & (V9["J"] <= 0), "J > 0 >= P": (V9["J"] > 0) & (V9["P"] <= 0), "both > 0": (V9["J"] > 0) & (V9["P"] > 0)}
for n, z in zones.items(): print(f"{n:12} {int((z & y).sum())} right {int((z & ~y).sum())} wrong |", " ".join(f"{k} {fast(y[z & ~np.isnan(v)], v[z & ~np.isnan(v)]):.3f}{'' if not np.isnan(v[z]).any() else ' (' + str(int((~np.isnan(v[z])).sum())) + ')'}" for k, v in V9.items()))
print("all          ", " ".join(f"{k} {fast(y, v):.3f}" for k, v in V9.items() if k != "T")); B9 = P5 + SAME * J5; print("sums: P+J %.3f, +S %.3f, +J0 %.3f, +EP0 %.3f, +(S+J0+EP0)/3 %.3f" % tuple(fast(y, B9 + SAME * q) for q in (0 * J5, LO(V9["S"]), LO(V9["J0"]), LO(V9["EP0"]), LO(V9["S+J0+EP0"]))))
