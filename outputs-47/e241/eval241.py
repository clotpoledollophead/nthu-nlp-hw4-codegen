"""E241: plain completions of other models (base models: base7b = Qwen2.5-Coder-7B, seedbase = Seed-Coder-8B-Base; seed = Seed-Coder-8B-Instruct) in sets of at most three model names. Each set uses the
votes, plain completions and option letters (W, M, MS) that its own models have; square roots of the shares with L2 = 1.0, letters with L2 = 0.05, one task (both wordings) left out at a time.
Usage: eval241.py [shuffle]. Written with Claude."""
import sys; sys.path.insert(0, "../e233")
from simple238 import *
import eval233 as Q3, itertools, json, os
from pathlib import Path as _P
sys.path.insert(0, "../e235"); import stack235 as S35
NAMES = {"7b": "Qwen2.5-Coder-7B-Instruct", "q3": "Qwen3-8B", "q35": "Qwen3.5-9B", "base7b": "Qwen2.5-Coder-7B", "seedbase": "Seed-Coder-8B-Base", "seed": "Seed-Coder-8B-Instruct", "openbase": "OpenCoder-8B-Base"}; VOTE = {"7b": [0], "q3": [1, 2], "q35": [3], "seed": [4]}
P88 = ("let_W", "many_M", "many_MS")
def have(m): f = O / f"e233/raw_{m}.jsonl"; return f.exists() and sum(1 for _ in open(f)) == 280
def cvset(models, rnd=None, new=(), form="each"):
    """The vote of one set of models; columns of the models in `new` are shuffled between the options if rnd is given. form: each = one plain column per model, mean = the mean of their shares in one
    column, 7b = only the 7B's plain completions (V88 as defined on 12-23)."""
    R = {}; plain = ["7b"] if form == "7b" else [m for m in models if m in RAWS]; vote = [(m, i) for m in models for i in VOTE.get(m, [])]; let = [m for m in models if m in LET]; LT = {} if not let else average([average([LET[m][p] for m in let]) for p in P88])
    for s in C.OPT:
        for t, q in C.OPT[s].items():
            keys = [V.K(o) for o in q["options"]]; b = list(base(s, t).values()) + [CHAT.get((s, t), {})]; cols = [(m, [b[i].get(k, 0) ** 0.5 for k in keys]) for m, i in vote]
            D_ = [shares(RAWS[m][s].get(t, []), max(len(RAWS[m][s].get(t, [])), 1)) for m in plain]
            if form == "mean": cols.append(("plain", [(sum(d.get(k, 0) for d in D_) / len(D_)) ** 0.5 for k in keys]))
            else: cols += [(m, [d.get(k, 0) ** 0.5 for k in keys]) for m, d in zip(plain, D_)]
            if let: d = LT.get((s, t), {}); top = max(d.values(), default=0); cols.append(("let", [max(d.get(k, -99) - top, -5.0) for k in keys]))
            if rnd: p = list(range(len(keys))); rnd.shuffle(p); cols = [(m, [c[i] for i in p] if m in new else c) for m, c in cols]
            R[s, t] = keys, np.array([c for _, c in cols]).T, keys.index(C.RIGHT[s][t]) if C.RIGHT[s][t] in keys else None
    lab = {k: (X, y) for k, (_, X, y) in R.items() if k[0] != "known" and y is not None}; pen = [1.0] * (len(vote) + (1 if form == "mean" else len(plain))) + [0.05] * bool(let); w, _ = fit2(list(lab.values()), pen); loss, ok = {}, {}
    for t in {t for _, t in lab}:
        v, _ = fit2([d for k, d in lab.items() if k[1] != t], pen)
        for s in SETS:
            if (s, t) in lab: loss[s, t] = nll(*lab[s, t], v); ok[s, t] = int(np.argmax(lab[s, t][0] @ v)) == lab[s, t][1]
    return w, loss, ok, [t for (s, t), (_, X, y) in R.items() if s == "known" and y is not None and int(np.argmax(X @ w)) == y]
def job(a): (models, form), seed, new = a; w, loss, ok, kn = cvset(models, None if seed is None else random.Random(seed), new, form); return f"{'+'.join(models)} {form}", seed, w, loss, ok, kn
import fix241 as F
IMP = os.environ.get("IMPORTS") != "0"  # plain completions with missing standard imports added (fix241.py), the default since 20:10
RAWS = {m: (F.fixed(m) if IMP else Q3.outputs(m)) for m in NAMES if have(m)}; G, P = parts(); LET = {m: {k: P[k][i] for k in P88} for i, m in enumerate(("q35", "q3", "7b"))}; CHAT = S35.column("seed")
def letters_of(paths):
    """{kind: {(set, task): {result: log of the mean letter probability over the orders}}} from probe files."""
    X = {}
    for r in (json.loads(l) for p in paths for l in open(p)):
        _, k, s, t, j = r["id"].split("|"); q = C.OPT[s][t]; o = r["order"] if "order" in r else q["orders"][int(j)]; ok = {c: v for c, v in r["p"].items() if "ABCDEF".index(c) < len(o)}; tot = sum(ok.values()) or 1; d = X.setdefault(k, {}).setdefault((s, t), Counter()); d["n"] += 1
        for c, v in ok.items(): d[V.K(q["options"][o["ABCDEF".index(c)]])] += v / tot
    return {k: {x: {a: float(np.log(max(v / d["n"], 1e-3))) for a, v in d.items() if a != "n"} for x, d in e.items()} for k, e in X.items()}
HX = _P(__file__).resolve().parent
if (HX / "MMS_seed.jsonl").exists() and sum(1 for _ in open(HX / "MMS_seed.jsonl")) == 2464 and sum(1 for _ in open(HX / "W_seed.jsonl")) == 616: L_ = letters_of([HX / "W_seed.jsonl", HX / "MMS_seed.jsonl"]); LET["seed"] = {"let_W": L_["W"], "many_M": L_["M"], "many_MS": L_["MS"]}
if __name__ == "__main__":
    share = lambda d, s, t: sum(V.K(o) == Q3.RIGHT[s][t] for o in d[s][t] if o) / max(len(d[s][t]), 1)
    for m, d in RAWS.items(): print(f"  plain {NAMES[m]:26s} majority / at least once / mean share of the right result:", " | ".join(f"{s} {sum(Q3.maj(d[s][t]) == Q3.RIGHT[s][t] for t in Q3.POOL[s])} / {sum(share(d, s, t) > 0 for t in Q3.POOL[s])} / {np.mean([share(d, s, t) for t in Q3.POOL[s]]):.3f}" for s in Q3.POOL))
    use = ["7b", "q3", "q35"] + [m for m in RAWS if m not in ("7b", "q3", "q35")]; full = ("7b", "q3", "q35"); SETS3 = [(full, "7b")]
    for c in [full] + [c for n in (2, 3) for c in itertools.combinations(use, n) if c != full]:
        n = sum(m in RAWS for m in c); SETS3 += [(c, f) for f in (("each", "mean") if n > 1 else ("each",) if n and c != full else ())]
    with get_context("fork").Pool(12) as p: Z = p.map(job, [(c, None, ()) for c in SETS3], chunksize=1)
    b = Z[0]; order = [Z[0]] + sorted(Z[1:], key=lambda z: np.mean(list(z[3].values())))
    for name, _, w, loss, ok, kn in order[:28]: x = [loss[k] - b[3][k] for k in loss]; T = total(ok); print(f"  {name:24s} {T['orig']} + {T['style']} = {sum(T.values())} | loss {np.mean(x):+.3f} +- {np.std(x) / len(x) ** .5:.3f} | affected {len(kn)}: {' '.join(sorted((t[5:] for t in kn), key=int))} | weights {w.round(2).tolist()}")
    for what, L_ in (("only the three models of V87", [z for z in Z if z[0].split()[0] == "7b+q3+q35"]), ("all sets", Z)):
        ok, ls, pick = {}, [], Counter()
        for t in {t for _, t in b[3]}: c = min(L_, key=lambda z: np.mean([v for k, v in z[3].items() if k[1] != t])); pick[c[0]] += 1; [(ok.__setitem__(k, v), ls.append(c[3][k] - b[3][k])) for k, v in c[4].items() if k[1] == t]
        T = total(ok); print(f"NESTED, {what}: {T['orig']} + {T['style']} = {sum(T.values())} | loss {np.mean(ls):+.3f} +- {np.std(ls) / len(ls) ** .5:.3f} |", dict(pick))
