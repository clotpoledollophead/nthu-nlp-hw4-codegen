"""E229 + E231 + E232 together, with the rule that was written before the other models' results: three groups of quick signals, each the plain average over all its models and prompts (nothing is
picked): rev = how well an option explains the description (4 examples; many examples with programs P and with results R), let = option letters after the four pick prompts, many = option letters
after many solved picks. Learned vote = the four kinds of votes (shares, L2 = 1.0) + the three groups (nats below the best option, cut off at 5, L2 = 0.05), one task left out at a time.
Passes: original descriptions >= 108 of 128, both sets >= 223 of 256, at most 2 of 40 shuffles of the signals reach the total. Usage: group231.py. Written with Claude."""
import sys; from eval231 import *
from multiprocessing import get_context
import random
R2 = O / "e232"
def many_rev(model):
    """P: mean over the option's programs; R: the results only."""
    P = {"P": {}, "R": {}}
    for r in map(json.loads, open(R2 / f"rev_{model}.jsonl")): _, kind, s, t, i, j = r["id"].split("|"); P[kind].setdefault((s, t), {}).setdefault(V.K(C.OPT[s][t]["options"][int(i)]), []).append(r["lp"])
    return {f"rev many {k}": {x: {a: float(np.mean(v)) for a, v in d.items()} for x, d in S.items()} for k, S in P.items()}
def groups():
    G = {"rev": [], "let": [], "many": []}; used = []
    for m in ("q35", "q3", "7b"):
        n = lambda p: sum(1 for _ in open(p)) if p.exists() else 0
        if n(C.H / f"probe_{m}.jsonl") == 3657: S = raw(m); G["rev"].append(S["rev"]); G["let"] += [S[k] for k in S if k.startswith("let") and k != "let all"]; used.append(f"probe {m}")
        if n(D / f"many_{m}.jsonl") == 3696: G["many"] += list(many(m).values()); used.append(f"many {m}")
        if n(R2 / f"rev_{m}.jsonl") == 2109: G["rev"] += list(many_rev(m).values()); used.append(f"rev {m}")
    print("signals used:", ", ".join(used)); return {k: average(v) for k, v in G.items() if v}
def total(ok):
    """Right answers over all 128 tasks of each set: the tasks without a choice (one result, or no right one) stay as in V87."""
    fixed = {s: sum(V.K(V.answer(E.M[s][t])) == E.R[s][t] for t in E.M[s] if (s, t) not in ok) for s in SETS}; return {s: fixed[s] + sum(v for k, v in ok.items() if k[0] == s) for s in SETS}
def shuffled_run(seed):
    rnd = random.Random(seed); S = []
    for sg in GR:
        X = {}
        for x, d in sg.items(): k = list(d); v = list(d.values()); rnd.shuffle(v); X[x] = dict(zip(k, v))
        S.append(X)
    return sum(total(test(S)[3]).values())
if __name__ == "__main__":
    G = groups(); GR = list(G.values()); b = test([]); show("votes alone", b); print("   all 128 + 128 tasks:", total(b[3]))
    for n in G: print(f"{'alone ' + alone(G[n]):26s}", end=" "); show("+ " + n, test([G[n]]), b)
    r = test(GR); show("+ all groups", r, b); T = total(r[3]); print("   RULE all 128 + 128 tasks:", T, "both", sum(T.values()), "(now 219)", "| affected tasks solved:", " ".join(sorted((t[5:] for t in r[4]), key=int)))
    fix = [f"{s}/{t[5:]}" for (s, t) in r[3] if r[3][s, t] and not b[3][s, t]]; bad = [f"{s}/{t[5:]}" for (s, t) in r[3] if not r[3][s, t] and b[3][s, t]]; print("   against votes alone: better", fix, "worse", bad)
    with get_context("fork").Pool(8) as p: S = p.map(shuffled_run, range(40))
    print("   shuffled: highest five", sorted(S)[-5:], "|", sum(x >= sum(T.values()) for x in S), "of 40 reach", sum(T.values()), "| PASSES" if sum(T.values()) >= 223 and T["orig"] >= 108 and sum(x >= sum(T.values()) for x in S) <= 2 else "| does not pass")
