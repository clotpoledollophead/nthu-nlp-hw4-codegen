"""E402: the plain mean of all six quick verdicts on the short descriptions (J and EP averaged over four points of their texts, S, X, and the two verdicts of Qwen3-8B) in the place of J or next to it. One candidate, no weights. Rule as in E401. Written with Claude."""
import os, sys, json; HZ = os.path.dirname(os.path.abspath(__file__)); OZ = os.path.dirname(HZ); sys.argv = ["eval401.py", f"{OZ}/e401/out401.jsonl"]; __file__ = f"{OZ}/e401/eval401.py"; exec(compile(open(__file__).read().split("rng = np.random.default_rng(401); PASS")[0].split("if NULL:")[0], "eval401", "exec"), globals())
from collections import defaultdict
KEYS = [(m, k) for m in ("short2", "orig") for t, k, y_, J, P, T, tot in rows(m) if k in one[m] and ("X", m, k) in SIG and ("S", m, k) in SIG]; assert len(KEYS) == len(y); mean_ = lambda v: sum(v) / len(v); READ, VAL = defaultdict(dict), defaultdict(list); d_ = lambda p, o: (p["b"] - p["a"]) * (1 if o == "old first" else -1)
for l in open(f"{OZ}/e400/early_lab.jsonl"): r = json.loads(l); m, kd, f, k, o, n, p = r["id"]; READ[(m, kd, k, o)][(n, p)] = d_(r["p"], o)
FILES = {("J", m): [f"dump_with_rules_{m}_dj.jsonl", f"dump_without_rules_{m}_dj.jsonl"] for m in ("short2", "orig")}; FILES |= {("EP", "short2"): ["dump_with_precedents_short2_xpr.jsonl"], ("EP", "orig"): ["dump_with_precedents_orig_pr.jsonl"]}
for (kd, m), fs in FILES.items():
    for f in fs:
        for l in open(f"{OZ}/v89nb/cache/{f}"):
            r = json.loads(l); k, o = r["key"].rsplit("|", 1); got = READ.get((m, kd, k, o))
            if got:
                for n, p in enumerate(r["p"]): e = d_(p, o); VAL[(kd, m, k)] += [e] + [got.get((0 if x == 0 else n, x), e) for x in (0, 300, 600)]
second = {m: {(k.split("|")[0], c["new"], c["old"]): c for k, c in json.load(open(f"{OZ}/v89nb/cache/comp_{m}_s6.json")).items()} for m in ("short2", "orig")}; S8 = lambda m, k: second[m][(k.split("|")[0], D[m][k]["new"], D[m][k]["old"])]
six = {"J mean": [mean_(VAL[("J",) + k]) for k in KEYS], "EP mean": [mean_(VAL[("EP",) + k]) for k in KEYS], "S": raw(6), "X": raw(5), "J8": [S8(*k)["with_q3"] if S8(*k).get("with_q3") is not None else S8(*k)["without_q3"] for k in KEYS], "EP8": [S8(*k)["prec_q3"] for k in KEYS]}
six = {k: np.array(v, float) for k, v in six.items()}; Q = sum(six.values()) / 6; rng = np.random.default_rng(402); PASS = []
for name, s in {**six, "Q": Q}.items(): print(f"{name:8}", " | ".join(f"{fast(y[z], s[z]):.3f}" for z in sets.values()))
print("P + J   ", " | ".join(f"{fast(y[z], base[z]):.3f}" for z in sets.values()))
for use, new in uses(Q).items():
    g = {n: gain(new, z) for n, z in sets.items()}; se = {n: spread(new, n, rng) for n in sets}; ok = g["both"] >= .01 - 1e-9 and g["both"] > se["both"] and min(g["practice"], g["labelled"]) >= -.01; PASS += [use] if ok else []
    print(f"P + Q {use:14}", " | ".join(f"{fast(y[z], new[z]):.3f} ({g[n]:+.3f} +- {se[n]:.3f})" for n, z in sets.items()), "PASSED" if ok else "")
print("rule:", "passed: " + ", ".join(PASS) if PASS else "not passed")
