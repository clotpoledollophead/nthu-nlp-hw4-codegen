"""E235: another code model (40 samples, the 7B's prompt) in the learned vote, in the place of each of the three models. Both wordings of the 128 labelled tasks, one task left out at a time,
L2 = 1.0. The candidates are the same for every combination (the union of all results), so that the losses can be compared. Rule, written before the results: 7B + Qwen3-8B + X must reach
>= 223 of 256 with >= 108 on the original descriptions to replace V87 (the same as in E230). Usage: eval235.py [NAME]. Written with Claude."""
import os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("OMP_NUM_THREADS", "1"); sys.path.insert(0, "../e222")
from learn222 import *
import random
from pathlib import Path
from multiprocessing import get_context
H = Path(__file__).resolve().parent; g = E.g; VALR = __import__("common216").VAL; ROWS = {"orig": E.ROW, "style": VALR, "test": E.ROW}
def small(v):
    """Integers that are too large for a float become text (they cannot equal any answer of the pool)."""
    if isinstance(v, int) and not isinstance(v, bool) and abs(v) > 10**300: return str(v)[:60]
    return [small(x) for x in v] if isinstance(v, list) else {k: small(x) for k, x in v.items()} if isinstance(v, dict) else v
def outputs(name, part="coder"):
    """{set: {task: results}} of the samples in PART_NAME.jsonl; every different program is run once."""
    store = H / f"outs_{part}_{name}.json"
    if not store.exists():
        D = [(r["id"].split("|"), r["texts"]) for r in map(json.loads, open(H / f"{part}_{name}.jsonl"))]; D = [(s, t, [g["clean_code"](x, ROWS[s][t]) for x in L]) for (s, t), L in D]; jobs = sorted({(s, t, c) for s, t, L in D for c in L if c})
        outs = dict(zip(jobs, g["sandbox_pool"].map(lambda j: g["collect_outputs"](ROWS[j[0]][j[1]], j[2]), jobs))); S = {}
        for s, t, L in D: S.setdefault(s, {})[t] = [outs.get((s, t, c), []) for c in L]
        json.dump(S, open(store, "w"))
    return small(json.load(open(store)))
def saved_test(name="seed-8b"):
    """Older answers of the same model and prompt for the test tasks (V37, 40 samples, original descriptions)."""
    P = json.load(open("../v78/panel_test.json")); return {t: [small(json.loads(k)) if k else [] for k in e.get(name, [])] for t, e in P.items() if e.get(name)}
maj = lambda L: (lambda c: c.most_common(1)[0][0] if c else None)(Counter(V.K(o) for o in L if o and not V.none(o)))
def fill128():
    """The analysis pool lacks the thinking models' answers to test task 128; V87's run has them (all 8 programs join the words into one string), so they are added here."""
    m = V.TEST["MBPP/128"]; F = O235 / "v87nb/reuse_final"
    if m["q3"]: return
    for f, n in (("qwen3_out.jsonl", "q3first"), ("qwen35_out.jsonl", "q35")):
        x = next(r for r in map(json.loads, open(F / f)) if r["id"] == "MBPP/128")["texts"]; m[n] = [g["collect_outputs"](E.ROW["MBPP/128"], g["clean_code"](y, E.ROW["MBPP/128"])) for y in x]
    m["q3"] = m["q3first"]; E.M["affected"]["MBPP/128"] = m
O235 = H.parent; fill128()
POOL = {**{w: E.M[w] for w in SETS}, "known": E.M["affected"]}; RIGHT = {**{w: E.R[w] for w in SETS}, "known": E.R["affected"]}
SQRT = False  # True: square roots of the shares (form235.py: lower loss), only shown next to the rule
def features(use, new, shuffle=None):
    """use: names among c7 q3 q35 x; q3 has two columns (before and after self-repair)."""
    T = {}
    for s in POOL:
        for t, m in POOL[s].items():
            x = new.get(s, {}).get(t, []); C = {"c7": [shares(m["c7"], max(len(m["c7"]), 1))], "q3": [shares(m["q3"], 4), shares(m["q3first"], 4)], "q35": [shares(m["q35"], 4)], "x": [shares(x, max(len(x), 1))]}; keys = sorted({k for L in C.values() for d in L for k in d})
            if not keys: continue
            if shuffle: p = keys[:]; shuffle.shuffle(p); mv = dict(zip(keys, p)); C["x"] = [{mv[k]: v for k, v in d.items()} for d in C["x"]]
            T[s, t] = keys, np.array([[d.get(k, 0.0) for n in use for d in C[n]] for k in keys]) ** (0.5 if SQRT else 1), keys.index(RIGHT[s][t]) if RIGHT[s][t] in keys else None
    return T
def run(use, new, l2=1.0, shuffle=None):
    T = features(use, new, shuffle); lab = {k: (X, y) for k, (_, X, y) in T.items() if k[0] in SETS and y is not None and len(X) > 1}; w = fit(list(lab.values()), l2); right = {s: set() for s in SETS}; loss = {}
    for t in {t for s, t in T if s in SETS}:
        v = fit([d for k, d in lab.items() if k[1] != t], l2)
        for s in SETS:
            if (s, t) in T:
                X, y = T[s, t][1:]; z = X @ v
                if y is not None and int(np.argmax(z)) == y: right[s].add(t)
                if (s, t) in lab: loss[s, t] = float(np.log(np.exp(z - z.max()).sum()) - z[y] + z.max())
    return right, loss, w, {t for (s, t), (_, X, y) in T.items() if s == "known" and y is not None and int(np.argmax(X @ w)) == y}
def root(use, new):
    global SQRT; SQRT = True; r = run(use, new); SQRT = False; return r
d = lambda a, c: " ".join(sorted((t[5:] for t in a - c), key=int)) or "-"
def show(name, r, b):
    x = [r[1][k] - b[1][k] for k in r[1] if k in b[1]]; print(f"  {name:32s} " + " | ".join(f"{s} {len(r[0][s])} (+{d(r[0][s], b[0][s])} -{d(b[0][s], r[0][s])})" for s in SETS) + f" | both {sum(map(len, r[0].values()))} | affected {len(r[3])}: {d(r[3], set())} | loss {np.mean(list(r[1].values())):.3f}, difference {np.mean(x):+.3f} +- {np.std(x) / len(x) ** .5:.3f} | weights {r[2].round(1).tolist()}")
def job(seed): return sum(map(len, run(["c7", "q3", "x"], NEW, 1.0, random.Random(seed))[0].values()))
if __name__ == "__main__":
    name = (sys.argv[1:] or ["seed"])[0]; NEW = outputs(name)
    if name == "seed": NEW["known"] = {t: v for t, v in saved_test().items() if t in POOL["known"]}
    print("alone (majority):", {s: f"7B {sum(maj(POOL[s][t]['c7']) == RIGHT[s][t] for t in POOL[s])}, {name} {sum(maj(NEW[s].get(t, [])) == RIGHT[s][t] for t in POOL[s])}, {name} right at least once {sum(RIGHT[s][t] in {V.K(o) for o in NEW[s].get(t, []) if o} for t in POOL[s])}" for s in POOL if s in NEW})
    C = {"7B + Qwen3-8B + Qwen3.5-9B (now)": ["c7", "q3", "q35"], "7B + Qwen3-8B": ["c7", "q3"], f"7B + Qwen3-8B + {name}": ["c7", "q3", "x"], f"7B + {name} + Qwen3.5-9B": ["c7", "x", "q35"], f"{name} + Qwen3-8B + Qwen3.5-9B": ["x", "q3", "q35"], "all four (not allowed)": ["c7", "q3", "q35", "x"]}
    with get_context("fork").Pool(10) as p: A = [p.apply_async(run, (u, NEW)) for u in C.values()]; Q = [p.apply_async(root, (u, NEW)) for u in C.values()]; Z = p.map_async(job, range(40), chunksize=1); A = [a.get() for a in A]; Q = [q.get() for q in Q]; S = Z.get()
    for n, x in zip(C, A): show(n, x, A[0])
    print("the same with square roots of the shares (difference to the first line above):")
    for n, x in zip(C, Q): show(n, x, A[0])
    r = A[2]; tot = sum(map(len, r[0].values()))
    print("RULE both", tot, "| shuffled: highest five", sorted(S)[-5:], "|", sum(x >= tot for x in S), "of 40 reach it |", "PASSES" if tot >= 223 and len(r[0]["orig"]) >= 108 and sum(x >= tot for x in S) <= 2 else "does not pass", "| good enough for the second final slot (>= 219):", tot >= 219)
