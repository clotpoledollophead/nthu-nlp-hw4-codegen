"""E222, first stage: does the learned vote improve with the second look (ES) and Qwen3.5-9B's choices? The rule was written before the results: L2 = 1.0, no interactions; original descriptions
>= 108 and both sets >= 222; and at most 5% of 40 runs with the new signals shuffled between the candidates of a task reach the same total. Usage: signals222.py [verdict] [fake:good|fake:random].
Written with Claude."""
import os, re, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("OMP_NUM_THREADS", "1")  # the shuffle test runs in 8 processes
from learn222 import *
import random
from multiprocessing import get_context
O = E.E.parent
def choices(q, answers):
    Q = json.load(open(str(q) + ".options.json")); D = {}
    for r in map(json.loads, open(answers)):
        _, t, k = r["id"].split("|"); m = re.findall(r"answer\W{0,6}\s*(?:option\s*)?\W{0,3}([A-F])\b", r["texts"][0], re.I); o = Q[t]["orders"][int(k)]; c = D.setdefault(t, Counter()); i = "ABCDEF".index(m[-1].upper()) if m else 99
        if i < len(o): c[V.K(Q[t]["options"][o[i]])] += 1 / len(Q[t]["orders"])
    return D
def verdicts(q, answers):
    C = json.load(open(str(q) + ".cand.json")); y, n, D = Counter(), Counter(), {}
    for r in map(json.loads, open(answers)):
        _, t, i = r["id"].split("|")
        for x in r["texts"]:
            m = re.findall(r"verdict\W{0,8}\s*(right|wrong|correct|incorrect)", x, re.I)
            if m: n[t, int(i)] += 1; y[t, int(i)] += m[-1].lower() in ("right", "correct")
    for (t, i), k in n.items(): D.setdefault(t, Counter())[C[t][i][0]] = y[t, i] / k
    return D
def collect(args):
    S = {w: {} for w in SETS}
    for w in SETS:
        for m in ("q3", "q35"): S[w]["es" + m] = {t: shares(E.N[w][t].get(m, []), 4) for t in E.N[w]}
    kb = {"orig": (O / "e221/kb.jsonl", O / "e221/kb_q35.jsonl"), "style": (O / "e214/vb.jsonl", O / "e214/vb_q35.jsonl")}
    if all(p[1].exists() for p in kb.values()):
        for w in SETS: S[w]["choice"] = choices(*kb[w])
    vd = {"orig": (O / "e221/v.jsonl", O / "e221/v_q35.jsonl"), "style": (O / "e220/val.jsonl", O / "e220/val_q35.jsonl")}
    if "verdict" in args:
        for w in SETS: S[w]["verdict"] = verdicts(*vd[w])
    for a in args:
        if a.startswith("fake:"):  # test of the method: a signal that is right 70% of the time on every disputed task, or a random one
            rnd = random.Random(1)
            for w in SETS:
                S[w]["fake"] = {}
                for t in E.M[w]:
                    keys = sorted({k for s in signals(w, t, []).values() for k in s})
                    if len(keys) > 1: S[w]["fake"][t] = {E.R[w][t] if a == "fake:good" and rnd.random() < 0.7 else rnd.choice(keys): 1.0}
    return S
def tables(S, shuffle=None):
    T = {}
    for w in SETS:
        T[w] = {}
        for t in E.M[w]:
            A = signals(w, t, []); B = {n: dict(S[w][n].get(t, {})) for n in S[w]}; keys = sorted({k for s in (*A.values(), *B.values()) for k in s})
            if not keys: continue
            if shuffle:  # the same support, given to other candidates of the task
                p = keys[:]; shuffle.shuffle(p); mv = dict(zip(keys, p)); B = {n: {mv[k]: v for k, v in s.items()} for n, s in B.items()}
            T[w][t] = keys, np.array([[s.get(k, 0.0) for s in (*A.values(), *B.values())] for k in keys])
    return T
def shuffled(seed): return sum(map(len, cv(tables(S, random.Random(seed)), 1.0).values()))
if __name__ == "__main__":
    base = {w: {t for t in E.M[w] if V.K(V.answer(E.M[w][t])) == E.R[w][t]} for w in SETS}; S = collect(sys.argv[1:]); T = tables(S); names = ["c7", "q3", "q3first", "q35", *S["orig"]]
    for w in SETS: print(w, "tasks with each new signal:", {n: len(d) for n, d in S[w].items()})
    total = {}
    for l2 in (1.0, 0.3, 3.0, 0.1):
        r = cv(T, l2); total[l2] = sum(map(len, r.values())); d = lambda a, b: " ".join(sorted((t[5:] for t in a - b), key=int)) or "-"
        print(("RULE " if l2 == 1.0 else "     ") + f"l2 {l2}: " + " | ".join(f"{w} {len(r[w])} (+{d(r[w], base[w])} | -{d(base[w], r[w])})" for w in SETS), "| both", total[l2], "(now 219)", "PASSES 1" if l2 == 1.0 and len(r["orig"]) >= 108 and total[l2] >= (223 if "verdict" in sys.argv else 222) else "")
    data = [(T[w][t][1], T[w][t][0].index(E.R[w][t])) for w in SETS for t in T[w] if E.R[w][t] in T[w][t][0] and len(T[w][t][0]) > 1]; print("weights:", dict(zip(names, fit(data, 1.0).round(1))))
    
    with get_context("fork").Pool(8) as pool: runs = pool.map(shuffled, range(2026, 2066))
    print("shuffled signals: totals", sorted(runs)[-5:], "highest five |", sum(x >= total[1.0] for x in runs), "of 40 reach", total[1.0])
