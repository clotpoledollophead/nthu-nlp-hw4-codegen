"""E233: programs that the models wrote as plain text completers: alone, and as more votes in the learned vote. New results become candidates too. Rule (written before any result): votes + the raw
votes of all three models (shares, L2 = 1.0, one task left out at a time): original descriptions >= 108, both sets >= 223, at most 2 of 40 shuffles of the raw votes reach the total.
Usage: eval233.py. Written with Claude."""
import os, re, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("OMP_NUM_THREADS", "1"); sys.path.insert(0, "../e222")
from learn222 import *
import random
from pathlib import Path
from multiprocessing import get_context
H = Path(__file__).resolve().parent; g = E.g; VALR = __import__("common216").VAL; ROWS = {"orig": E.ROW, "style": VALR, "known": E.ROW, "test": E.ROW}
def outputs(model, prefix="raw"):
    """{set: {task: results of the samples}}; every different program is run once."""
    store = H / f"outs_{prefix}_{model}.json"; src = H / f"{prefix}_{model}.jsonl"
    if not store.exists():
        D = [(r["id"].split("|")[1:], [re.split(r"\n(?:# (?:Task|Function|Call):|```)", x)[0].strip("\n") for x in r["texts"]]) for r in map(json.loads, open(src))]; jobs = sorted({(s, t, c) for (s, t), L in D for c in L}); outs = dict(zip(jobs, g["sandbox_pool"].map(lambda j: g["collect_outputs"](ROWS[j[0]][j[1]], j[2]), jobs))); S = {}
        for (s, t), L in D: S.setdefault(s, {})[t] = [outs[s, t, c] for c in L]
        json.dump(S, open(store, "w"))
    return json.load(open(store))
maj = lambda L: (lambda c: c.most_common(1)[0][0] if c else None)(Counter(V.K(o) for o in L if o and not V.none(o)))
POOL = {**{w: E.M[w] for w in SETS}, "known": E.M["affected"]}; RIGHT = {**{w: E.R[w] for w in SETS}, "known": E.R["affected"]}
def table4(raws, shuffle=None):
    T = {}
    for s in POOL:
        for t, m in POOL[s].items():
            A = [shares(m["c7"], max(len(m["c7"]), 1)), *(shares(m[n], 4) for n in ("q3", "q3first", "q35"))]; B = [shares(r[s].get(t, []), max(len(r[s].get(t, [])), 1)) for r in raws]; keys = sorted({k for x in A + B for k in x})
            if not keys: continue
            if shuffle: p = keys[:]; shuffle.shuffle(p); mv = dict(zip(keys, p)); B = [{mv[k]: v for k, v in x.items()} for x in B]
            T[s, t] = keys, np.array([[x.get(k, 0.0) for x in A + B] for k in keys]), keys.index(RIGHT[s][t]) if RIGHT[s][t] in keys else None
    return T
def run(raws, l2=1.0, shuffle=None):
    T = table4(raws, shuffle); lab = {k: (X, y) for k, (_, X, y) in T.items() if k[0] in SETS and y is not None and len(X) > 1}; w = fit(list(lab.values()), l2); right = {s: set() for s in SETS}; loss = {}
    for t in {t for s, t in T if s in SETS}:
        v = fit([d for k, d in lab.items() if k[1] != t], l2)
        for s in SETS:
            if (s, t) in T:
                X, y = T[s, t][1:]; z = X @ v
                if y is not None and int(np.argmax(z)) == y: right[s].add(t)
                if (s, t) in lab: loss[s, t] = float(np.log(np.exp(z - z.max()).sum()) - z[y] + z.max())
    kn = {t for (s, t), (_, X, y) in T.items() if s == "known" and y is not None and int(np.argmax(X @ w)) == y}; return right, loss, w, kn
def job(seed): r = run(RAW, 1.0, random.Random(seed))[0]; return sum(map(len, r.values()))
if __name__ == "__main__":
    M = [m for m in ("7b", "q3", "q35") if (H / f"raw_{m}.jsonl").exists() and sum(1 for _ in open(H / f"raw_{m}.jsonl")) == 280]; D = {m: outputs(m) for m in M}; b = run([]); d = lambda a, c: " ".join(sorted((t[5:] for t in a - c), key=int)) or "-"
    print("7B in the pipeline alone:", {s: sum(maj(POOL[s][t]["c7"]) == RIGHT[s][t] for t in POOL[s]) for s in POOL})
    for m in M: print(f"  raw {m:3s} alone:", {s: sum(maj(D[m][s][t]) == RIGHT[s][t] for t in POOL[s]) for s in POOL}, "| right at least once", {s: sum(RIGHT[s][t] in {V.K(o) for o in D[m][s][t] if o} for t in POOL[s]) for s in POOL}, "| affected solved:", d({t for t in POOL["known"] if maj(D[m]["known"][t]) == RIGHT["known"][t]}, set()))
    print("votes now: right", {s: len(b[0][s]) for s in SETS}, "affected", len(b[3]), "loss", round(float(np.mean(list(b[1].values()))), 3))
    for use in [[m] for m in M] + ([M] if len(M) > 1 else []):
        r = run([D[m] for m in use]); common = [k for k in r[1] if k in b[1]]; x = [r[1][k] - b[1][k] for k in common]; print(f"votes + raw {'+'.join(use):10s}: " + " | ".join(f"{s} {len(r[0][s])} (+{d(r[0][s], b[0][s])} -{d(b[0][s], r[0][s])})" for s in SETS), "| both", sum(map(len, r[0].values())), "| affected", len(r[3]), d(r[3], set()), f"| loss difference {np.mean(x):+.3f} +- {np.std(x) / len(x) ** .5:.3f} | weights", r[2].round(1).tolist())
    RAW = [D[m] for m in M]; r = run(RAW); tot = sum(map(len, r[0].values()))
    with get_context("fork").Pool(8) as p: S = p.map(job, range(40))
    print("RULE both", tot, "| shuffled: highest five", sorted(S)[-5:], "|", sum(x >= tot for x in S), "of 40 reach it", "| PASSES" if len(M) == 3 and tot >= 223 and len(r[0]["orig"]) >= 108 and sum(x >= tot for x in S) <= 2 else "| does not pass")
