"""E243: is the small LoRA judge good enough to take the place of Qwen3.5-9B? Rules, written before any result (12-23 21:20):
  (1) choice of the small model: the lowest mean log-loss on held-out pairs (right result against a wrong one) of the trained models; only this one goes on;
  (2) replaces Qwen3.5-9B on the labelled tasks: the learned vote of 7B + Qwen3-8B (votes, plain completions, letters) + small judge has at least 225 right answers of 256, orig >= 108, style >= 115
      (without the judge: 223), and at most 2 of 40 shuffles of its scores between the options of a task reach that total;
  (3) then the whole version on the test, read by description: clearly better than V87 at least 3 times more often than clearly worse.
Usage: eval243.py NAME [NAME ...]. Written with Claude."""
import os, sys; NAMES_ = sys.argv[1:]; sys.argv = sys.argv[:1]; OUT243 = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(OUT243, "../e241")); sys.path.insert(0, os.getcwd())
from form241 import *
D243 = json.load(open(os.path.join(OUT243, "data243.json"))); OP = D243["options"]; sig = lambda x: 1 / (1 + np.exp(-x))
def pair_stats(S):
    """Held-out pairs with exactly one right result: {kind: (n, share preferred correctly, mean log-loss)}"""
    r = {"number": [], "other": []}
    for k, d in S.items():
        y = OP[k]["right"]
        for p, z in d.items():
            i, j = map(int, p.split("|"))
            if y in (i, j) and i != j: r["number" if OP[k]["number"] else "other"].append(z if i == y else -z)
    return {k: (len(v), float(np.mean([x > 0 for x in v])), float(np.mean([-np.log(sig(x)) for x in v]))) for k, v in r.items() if v}
def option_scores(S):
    """{(set, task): {result: mean log-odds against the other options}}"""
    R = {}
    for k, d in S.items():
        n = len(OP[k]["keys"]); m = [[] for _ in range(n)]
        for p, z in d.items(): i, j = map(int, p.split("|")); m[i].append(z); m[j].append(-z)
        R[tuple(k.split("|"))] = {OP[k]["keys"][i]: float(np.mean(x)) for i, x in enumerate(m) if x}
    return R
def best_right(S): R = option_scores(S); return sum(max(d, key=d.get) == OP["|".join(k)]["keys"][OP["|".join(k)]["right"]] for k, d in R.items() if OP["|".join(k)]["right"] is not None), len(R)
def cv243(sc, rnd=None, form="each"):
    """The learned vote of the 7B and Qwen3-8B with the judge's scores as one more column (sc = None: without it)."""
    R = {}; LT = average([average([LET[m][p] for m in ("7b", "q3")]) for p in ("many_MS",)])
    for s in SETS:
        for t, q in C.OPT[s].items():
            keys = [V.K(o) for o in q["options"]]; b = list(base(s, t).values()); cols = [[b[i].get(k, 0) ** 0.5 for k in keys] for i in (0, 1, 2)]
            for m in ("7b", "q3"): d = shares(RAWS[m][s].get(t, []), max(len(RAWS[m][s].get(t, [])), 1)); cols.append([d.get(k, 0) ** 0.5 for k in keys])
            l = LT.get((s, t), {}); top = max(l.values(), default=0); cols.append([max(l.get(k, -99) - top, -5.0) for k in keys])
            if sc is not None:
                d = sc.get((s, t), {}); low = min(d.values(), default=0.0); c = [max(-5.0, min(5.0, d.get(k, low))) for k in keys]
                if rnd: rnd.shuffle(c)
                cols.append(c)
            R[s, t] = np.array(cols).T, keys.index(C.RIGHT[s][t]) if C.RIGHT[s][t] in keys else None
    lab = {k: v for k, v in R.items() if v[1] is not None}; pen = [1.0] * 5 + [0.05] + [0.05] * (sc is not None); w = fit2(list(lab.values()), pen)[0]; ok, loss = {}, {}
    for t in {t for _, t in lab}:
        v = fit2([d for k, d in lab.items() if k[1] != t], pen)[0]
        for s in SETS:
            if (s, t) in lab: loss[s, t] = nll(*lab[s, t], v); ok[s, t] = int(np.argmax(lab[s, t][0] @ v)) == lab[s, t][1]
    return total(ok), loss, w
def shuffled(a): sc, seed = a; T = cv243(sc, random.Random(seed))[0]; return sum(T.values())
if __name__ == "__main__":
    T0, L0, w0 = cv243(None); print("7B + Qwen3-8B without the judge:", T0, sum(T0.values()), "| weights", w0.round(2).tolist()); LL = {}
    for n in NAMES_:
        S = json.load(open(os.path.join(OUT243, f"scores_{n}.json")))
        for k in ("zero", "lora"):
            p = pair_stats(S[k]); b, m = best_right(S[k]); print(f"{n} {'untrained' if k == 'zero' else 'trained  '}: " + " | ".join(f"{x}: {a} pairs, right one preferred {q:.0%}, log-loss {l:.3f}" for x, (a, q, l) in p.items()), f"| right result ranked first on {b} of {m} disputed task versions")
            if k == "lora": LL[n] = sum(a * l for a, q, l in p.values()) / sum(a for a, *_ in p.values())
    best = min(LL, key=LL.get); print("chosen by held-out log-loss:", best, {n: round(x, 3) for n, x in LL.items()})
    for n in NAMES_:
        sc = option_scores(json.load(open(os.path.join(OUT243, f"scores_{n}.json")))["lora"]); T, L, w = cv243(sc); x = [L[k] - L0[k] for k in L]; print(f"{'-> ' if n == best else '   '}{n}: learned vote with the judge {T['orig']} + {T['style']} = {sum(T.values())} | loss {np.mean(x):+.3f} +- {np.std(x) / len(x) ** .5:.3f} | weights {w.round(2).tolist()}")
        if n == best:
            with get_context("fork").Pool(10) as p: Z = p.map(shuffled, [(sc, i) for i in range(40)], chunksize=1)
            n_ = sum(T.values()); print(f"   shuffled: highest {sorted(Z)[-5:]}, {sum(z >= n_ for z in Z)} of 40 reach {n_} |", "PASSES (2)" if n_ >= 225 and T["orig"] >= 108 and T["style"] >= 115 and sum(z >= n_ for z in Z) <= 2 else "does not pass (2)")
