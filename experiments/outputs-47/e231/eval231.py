"""E231/E229: every quick signal alone and in the vote. For each model and prompt: right options on the disputed labelled tasks (both wordings) and on the affected tasks, weight per nat, loss of the
task left out. Then the averages over prompts and models. Usage: eval231.py [q3 7b q35]. Written with Claude."""
import sys; sys.path.insert(0, "../e229"); from scale229 import *
from pathlib import Path
D = Path(__file__).resolve().parent
def many(model):
    let = {}
    for r in map(json.loads, open(D / f"many_{model}.jsonl")):
        _, kind, s, t, k = r["id"].split("|"); o = r["order"]; ok = {c: v for c, v in r["p"].items() if "ABCDEF".index(c) < len(o)}; tot = sum(ok.values()) or 1; d = let.setdefault("many " + kind, {}).setdefault((s, t), Counter())
        for c, v in ok.items(): d[V.K(C.OPT[s][t]["options"][o["ABCDEF".index(c)]])] += v / tot / 8
    return {k: {x: {a: float(np.log(max(v, 1e-3))) for a, v in d.items()} for x, d in S.items()} for k, S in let.items()}
def average(L):
    """Mean of several signals in nats, each measured from its best option."""
    X = {x for S in L for x in S}; return {x: {k: float(np.mean([S.get(x, {}).get(k, -7) - max(S.get(x, {}).values(), default=0) for S in L])) for k in {k for S in L for k in S.get(x, {})}} for x in X}
def alone(S):
    out = []
    for s in C.OPT: can = [t for t in C.OPT[s] if C.RIGHT[s][t] in map(V.K, C.OPT[s][t]["options"])]; out.append(f"{sum(max(S[s, t], key=S[s, t].get) == C.RIGHT[s][t] for t in can if (s, t) in S)}/{len(can)}")
    return " ".join(out)
if __name__ == "__main__":
    b = test([]); show("votes alone", b); ALL = {}
    for m in sys.argv[1:] or ["q35", "q3", "7b"]:
        S = {}
        if (C.H / f"probe_{m}.jsonl").exists() and sum(1 for _ in open(C.H / f"probe_{m}.jsonl")) == 3657: S.update({k: v for k, v in raw(m).items() if k != "let all"})
        if (D / f"many_{m}.jsonl").exists() and sum(1 for _ in open(D / f"many_{m}.jsonl")) == 3696: S.update(many(m))
        for n in S: print(f"{'alone ' + alone(S[n]):28s}", end=" "); show(f"{m} {n}", test([S[n]]), b)
        ALL[m] = S
    M = [m for m in ALL if ALL[m]]
    if len(M) > 1:
        G = {"rev, all models": [ALL[m]["rev"] for m in M if "rev" in ALL[m]], "let (4 prompts), all models": [ALL[m][k] for m in M for k in ALL[m] if k.startswith("let")], "many, all models": [ALL[m][k] for m in M for k in ALL[m] if k.startswith("many")]}; G = {k: average(v) for k, v in G.items() if v}
        for n in G: print(f"{'alone ' + alone(G[n]):28s}", end=" "); show(n, test([G[n]]), b)
        show("all of these groups", test(list(G.values())), b)
