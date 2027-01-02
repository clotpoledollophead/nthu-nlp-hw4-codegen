"""Scores the batch of 12-26 (E423, E424, E426) by the rules written before the results (EXPERIMENTS.md). For every new kind of evidence X: the separation of P + J and P + J + X (weight 0.54) on the filtered practice set and on the labelled tasks without the rule tasks; then comp files
with X in the field "au_room" (evidence "ER" of choose369.py) are written for the nested check. P9 (E426) = the plain evidence as the mean of nine instead of six forms, written as field "plain".
Usage: evalbatch.py NAME=SPEC ...   SPEC letters:FILE[,FILE..] (E423, one-letter readings) | shares:FILE[,FILE..] (E424, mean share difference) | plain:FILE,FILE,FILE (E426). Generative AI usage: written with help from Claude."""
import json, math, os, sys
SPEC9 = [a.split("=", 1) for a in sys.argv[1:]]; HB = os.path.dirname(os.path.abspath(__file__)); OB = os.path.dirname(HB); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{OB}/v89nb")
from score89 import BE, V, signal, lo, SAME
LAB9 = json.load(open(f"{OB}/v89nb/cache/lab89.json")); OWN9 = json.load(open(f"{OB}/v89nb/own89.json")); KEEP9 = set(json.load(open(f"{OB}/e308/kept308_form.json"))); DOUBT = {f"MBPP/{x}" for x in "143 159 452 857 838".split()}
C9 = {m: json.load(open(f"{OB}/v89nb/cache/comp_{m}{t}.json")) for m, t in (("test", "_v101"), ("orig", "_v101"), ("short2", "_ek"))}
C9 = {m: {k: c for k, c in D.items() if (m != "short2" or k.split("|")[0] in KEEP9) and (m != "test" or c["own"])} for m, D in C9.items()}
path = lambda f: f if f.startswith("/") else f"{OB}/{f}"
def auc(a, b): return sum((x > y) + (x == y) / 2 for x in a for y in b) / (len(a) * len(b)) if a and b else float("nan")
def letters(files):
    P = {}
    for f in files:
        for r in map(json.loads, open(path(f))):
            kind, rep, order, m, k = r["id"].split("|", 4); a, b = r["p"]["A"], r["p"]["B"]
            if a + b > 0: P.setdefault((m, k), []).append((b - a) / (a + b) * (1 if order == "old first" else -1))
    return {x: sum(v) / len(v) for x, v in P.items()}
def shares(files):
    D = [json.load(open(path(f))) for f in files]; X = {}
    for m in C9:
        for k, c in C9[m].items():
            i = f"{m}|{k.split('|')[0]}"
            if all(i in d for d in D): n, o = V.K(json.loads(c["new"])), V.K(json.loads(c["old"])); X[m, k] = [d[i].get(n, 0) - d[i].get(o, 0) for d in D]
    return X
def report(name, value, replace=None):
    row = []
    for m in ("orig", "short2"):
        R, W = [], []
        for k, c in C9[m].items():
            t = k.split("|")[0]; x = value.get((m, k))
            if x is None or (m == "orig" and t in BE) or t in DOUBT and m == "short2": continue
            ref = V.K(LAB9[m][t]["ref"]); n, o = V.K(json.loads(c["new"])) == ref, V.K(json.loads(c["old"])) == ref
            if n == o: continue
            j, p = SAME * lo(signal(c, "J") or 0), lo(signal(c, "P") or 0); (R if n else W).append((x, j + p, j + p + SAME * lo(x) if not replace else j + lo(x)))
        v = [auc([r[i] for r in R], [r[i] for r in W]) for i in range(3)]; row.append((v, len(R), len(W)))
    d = [v[2] - v[1] for v, *_ in row]; ok = sum(d) / 2 >= 0.02 and min(d) >= -0.01
    print(f"{name:22}", " | ".join(f"{m}: alone {v[0]:.3f}, P+J {v[1]:.3f}, {'P9+J' if replace else 'P+J+X'} {v[2]:.3f} ({a}/{b})" for m, (v, a, b) in zip(("labelled", "practice"), row)), f"| mean {sum(d) / 2:+.3f}", "PASSED rule 1" if ok else "failed rule 1", flush=True)
for name, spec in SPEC9:
    kind, files = spec.split(":"); files = files.split(",")
    if kind == "letters": X = letters(files)
    else: raw = shares(files); X = {x: sum(v) / len(v) for x, v in raw.items()}
    if kind == "plain": X = {(m, k): (6 * C9[m][k]["plain"] + sum(raw[m, k])) / (6 + len(files)) for m, k in raw if C9[m][k].get("plain") is not None}
    report(name, X, replace=kind == "plain")
    for m, D in C9.items():
        json.dump({k: {**c, **({"plain": X[m, k]} if kind == "plain" and (m, k) in X else {"au_room": X.get((m, k))})} for k, c in D.items()}, open(f"{OB}/v89nb/cache/comp_{m}_b{name}.json", "w"))
    top = sorted(((x, k) for (m, k), x in X.items() if m == "test"), reverse=True)[:12]; print("   test, strongest for a rival:", ", ".join(f"{k[5:]} {x:+.2f}" for x, k in top))
