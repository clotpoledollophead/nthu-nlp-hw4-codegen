"""E238b: how few signals keep the result of "votes + plain completions + quick groups"? Every signal is the mean over the models that have it. A simpler version needs less code in the notebook.
Usage: simple238.py. Written with Claude."""
from full233 import *
def parts():
    P = {}
    for m in ("q35", "q3", "7b"):
        S = raw(m); P.setdefault("rev", []).append(S["rev"]); [P.setdefault(k.replace(" ", "_"), []).append(S[k]) for k in S if k.startswith("let") and k != "let all"]; [P.setdefault(k.replace(" ", "_"), []).append(v) for k, v in many(m).items()]
        if (R2 / f"rev_{m}.jsonl").exists(): [P.setdefault(k.replace(" ", "_"), []).append(v) for k, v in many_rev(m).items()]
    return {k: average(v) for k, v in P.items()}, P
if __name__ == "__main__":
    M, RW = raws_of(); RW = RW[:1]; G, P = parts(); print("signals:", {k: len(v) for k, v in P.items()}, "| plain completions:", M[:1]); L4 = average([S for k in P if k.startswith("let") for S in P[k]]); MA = average([S for k in P if k.startswith("many") for S in P[k]])
    A = {"votes": ([], []), "votes + plain": (RW, []), **{f"+ {k}": (RW, [G[k]]) for k in G}, "+ let (4 prompts)": (RW, [L4]), "+ many (3 prompts)": (RW, [MA]), "+ let_W + rev": (RW, [G["let_W"], G["rev"]]), "+ let_W + many_MS": (RW, [G["let_W"], G["many_MS"]]), "+ let_W + many_M": (RW, [G["let_W"], G["many_M"]]), "+ mean(let_W, many_M, many_MS)": (RW, [average([G["let_W"], G["many_M"], G["many_MS"]])]), "+ mean(let_W, many_MS, rev)": (RW, [average([G["let_W"], G["many_MS"], G["rev"]])]), "+ let + many": (RW, [L4, MA]), "+ let_W, no plain": ([], [G["let_W"]]), "+ many_MS, no plain": ([], [G["many_MS"]])}
    with get_context("fork").Pool(10) as p: Z = [p.apply_async(cv6, (r, [], s)) for r, s in A.values()]; Z = [z.get() for z in Z]
    for n, r in zip(A, Z): w, se, loss, ok, kn = r; T = total(ok); x = [loss[k] - Z[0][2][k] for k in loss]; print(f"  {n:34s} orig {T['orig']} style {T['style']} both {sum(T.values())} | loss {np.mean(x):+.3f} +- {np.std(x) / len(x) ** .5:.3f} | affected {len(kn)}: {' '.join(sorted((t[5:] for t in kn), key=int))} | weights {w.round(2).tolist()}")
