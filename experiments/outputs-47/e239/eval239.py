"""E239: the new solved-example prompts (W4 W8 W12 A4 V4, 8 orders) next to the old ones (W M MS), each as the mean over the three models, in the learned vote "votes + plain completions of the 7B +
letters". Every prompt alone in the vote, a few means, then the nested check (the combination with the lowest loss on the other tasks answers a task) and the same choice with shuffled signals.
Rule (written before the results): the nested total must be above 225 (223 before the import repair of 12-23 20:10) to change the definition of V88. Usage: eval239.py [MODEL ...]. Written with Claude."""
import sys; ARGS = sys.argv[1:]; sys.path.insert(0, "../e233")
from simple238 import *
sys.path.insert(0, "../e241"); import fix241 as F  # plain completions with missing standard imports added
H9 = _P(__file__).resolve().parent
def letters9(m):
    """{kind: {(set, task): {result: log of the mean probability over the orders}}}"""
    S = {}
    for r in map(json.loads, open(H9 / f"q239_{m}.jsonl")):
        _, k, s, t, i = r["id"].split("|"); o = r["order"]; ok = {c: v for c, v in r["p"].items() if "ABCDEF".index(c) < len(o)}; tot = sum(ok.values()) or 1; d = S.setdefault(k, {}).setdefault((s, t), Counter()); d["n"] += 1
        for c, v in ok.items(): d[V.K(C.OPT[s][t]["options"][o["ABCDEF".index(c)]])] += v / tot
    return {k: {x: {a: float(np.log(max(v / d["n"], 1e-3))) for a, v in d.items() if a != "n"} for x, d in X.items()} for k, X in S.items()}
def run1(a):
    name, seed = a; r, s = COMB[name]; w, se, loss, ok, kn = cv6(r, [], s, None if seed is None else random.Random(seed)); return name, seed, sum(total(ok).values()), float(np.mean(list(loss.values()))), loss, ok, kn, w
if __name__ == "__main__":
    MOD = [m for m in ("q35", "q3", "7b") if (H9 / f"q239_{m}.jsonl").exists()] if not ARGS else ARGS; N9 = {m: letters9(m) for m in MOD}; full = lambda S: len(S) == sum(len(C.OPT[s]) for s in C.OPT); KIND = [k for k in ("W4", "W8", "W12", "A4", "V4") if all(k in N9[m] and full(N9[m][k]) for m in MOD)]; print("models", MOD, "| complete kinds", KIND)
    RW = [F.fixed("7b")]; G, P = parts()
    for k in KIND: print(f"  {k:4s} alone (orig, style, affected): " + " | ".join(f"{m} {alone(N9[m][k])}" for m in MOD) + f" | mean {alone(average([N9[m][k] for m in MOD]))}")
    print(f"  old W alone: mean {alone(G['let_W'])}"); E9 = {k: average([N9[m][k] for m in MOD]) for k in KIND}; PX = average([G["let_W"], G["many_M"], G["many_MS"]]); res = [k for k in ("W4", "W8", "W12") if k in E9]
    COMB = {"votes": ([], []), "votes + plain": (RW, []), "old W": (RW, [G["let_W"]]), "old M": (RW, [G["many_M"]]), "old MS": (RW, [G["many_MS"]]), "V88 now (W, M, MS)": (RW, [PX]), **{k: (RW, [E9[k]]) for k in KIND}}
    if len(res) > 1: COMB["mean of " + " ".join(res)] = (RW, [average([E9[k] for k in res])]); COMB["mean of " + " ".join(res) + " M MS"] = (RW, [average([E9[k] for k in res] + [G["many_M"], G["many_MS"]])])
    if {"A4", "W8"} <= set(E9): COMB["mean of A4 and " + " ".join(res)] = (RW, [average([E9["A4"]] + [E9[k] for k in res])])
    if "V4" in E9: COMB["V4 without plain"] = ([], [E9["V4"]])
    with get_context("fork").Pool(12) as p: Z = p.map(run1, [(n, None) for n in COMB] + [(n, i) for i in range(40) for n in COMB if n != "votes"], chunksize=8)
    real = [z for z in Z if z[1] is None]; b = real[0]
    for n, _, tot, l, loss, ok, kn, w in real: x = [loss[k] - b[4][k] for k in loss]; T = total(ok); print(f"  {n:34s} {T} both {tot} | loss {np.mean(x):+.3f} +- {np.std(x) / len(x) ** .5:.3f} | affected {len(kn)}: {' '.join(sorted((t[5:] for t in kn), key=int))} | weights {w.round(2).tolist()}")
    S = {}; [S.setdefault(z[1], []).append(z) for z in Z if z[1] is not None]; mt, ml = [max(z[2] for z in L) for L in S.values()], [min(z[3] for z in L) for L in S.values()]; bt, bl = max(z[2] for z in real[1:]), min(z[3] for z in real[1:]); print(f"best real total {bt}, loss {bl:.3f} | best of all with shuffled signals: {sorted(mt)[-5:]}, {sum(x >= bt for x in mt)} of 40 reach {bt}, {sum(x <= bl for x in ml)} have such a low loss")
    ok, pick = {}, Counter()
    for t in {t for _, t in b[4]}:
        c = min(real, key=lambda z: np.mean([v for k, v in z[4].items() if k[1] != t])); pick[c[0]] += 1; [ok.__setitem__(k, v) for k, v in c[5].items() if k[1] == t]
    T = total(ok); print("NESTED", T, "both", sum(T.values()), dict(pick), "| changes V88's definition:", sum(T.values()) > 225)
