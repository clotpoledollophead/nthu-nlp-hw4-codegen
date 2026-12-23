"""E238c: how much of the best simple combination is luck? (1) The same choice among the same 21 combinations is repeated 60 times with the new signals shuffled between the options of every task:
how often does the best of them reach the real best? (2) Nested check: for every task the combination is chosen on the other tasks only (lowest loss) and then used for that task. (3) A few fixed
combinations with the back-translation (rev). Usage: luck238.py. Written with Claude."""
from simple238 import *
from itertools import chain
def combos(G, L4, MA, RW):
    return {"votes": ([], []), "votes + plain": (RW, []), **{f"+ {k}": (RW, [G[k]]) for k in G}, "+ let": (RW, [L4]), "+ many": (RW, [MA]), "+ let_W + rev": (RW, [G["let_W"], G["rev"]]), "+ let_W + many_MS": (RW, [G["let_W"], G["many_MS"]]), "+ let_W + many_M": (RW, [G["let_W"], G["many_M"]]), "+ picks after examples": (RW, [PX]), "+ mean(W, MS, rev)": (RW, [average([G["let_W"], G["many_MS"], G["rev"]])]), "+ let + many": (RW, [L4, MA]), "+ picks after examples + rev": (RW, [PX, G["rev"]]), "+ picks after examples, no plain": ([], [PX]), "+ mean(picks after examples, rev)": (RW, [average([PX, G["rev"]])])}
def run1(a):
    name, seed = a; r, s = COMB[name]; w, se, loss, ok, kn = cv6(r, [], s, None if seed is None else random.Random(seed)); return name, seed, sum(total(ok).values()), float(np.mean([loss[k] for k in loss])), loss, ok, kn, w
if __name__ == "__main__":
    M, RW = raws_of(); RW = RW[:1]; G, P = parts(); L4 = average([S for k in P if k.startswith("let") for S in P[k]]); MA = average([S for k in P if k.startswith("many") for S in P[k]]); PX = average([G["let_W"], G["many_M"], G["many_MS"]]); COMB = combos(G, L4, MA, RW)
    with get_context("fork").Pool(12) as p: Z = p.map(run1, [(n, None) for n in COMB] + [(n, i) for i in range(60) for n in COMB if n != "votes"], chunksize=8)
    real = [z for z in Z if z[1] is None]; b = real[0]
    for n, _, tot, l, loss, ok, kn, w in real[-6:]: x = [loss[k] - b[4][k] for k in loss]; T = total(ok); print(f"  {n:36s} {T} both {tot} | loss {np.mean(x):+.3f} +- {np.std(x) / len(x) ** .5:.3f} | affected {len(kn)}: {' '.join(sorted((t[5:] for t in kn), key=int))} | weights {w.round(2).tolist()}")
    best_tot, best_loss = max(z[2] for z in real[1:]), min(z[3] for z in real[1:]); S = {}
    for z in Z:
        if z[1] is not None: S.setdefault(z[1], []).append(z)
    mt, ml = [max(z[2] for z in L) for L in S.values()], [min(z[3] for z in L) for L in S.values()]; print(f"real: best total {best_tot}, best loss {best_loss:.3f} | shuffled, best of all combinations: totals {sorted(mt)[-6:]}, {sum(x >= best_tot for x in mt)} of 60 reach {best_tot}; {sum(x >= 223 for x in mt)} reach 223; losses {[round(x, 3) for x in sorted(ml)[:4]]}, {sum(x <= best_loss for x in ml)} of 60 as low")
    tasks = {t for _, t in b[4]}; ok, pick = {}, Counter()
    for t in tasks:
        c = min(real, key=lambda z: np.mean([v for k, v in z[4].items() if k[1] != t])); pick[c[0]] += 1; [ok.__setitem__(k, v) for k, v in c[5].items() if k[1] == t]
    print("nested choice (the combination is chosen without the task):", total(ok), "both", sum(total(ok).values()), dict(pick))
