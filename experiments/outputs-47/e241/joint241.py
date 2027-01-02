"""Labelled tasks: how reliable is the favourite of the plain completions when it differs from V87's answer, by the number of sources that share it? Sources: favourites of the plain completions of the 7B, Qwen3-8B
and Qwen3.5-9B, and of the 7B's normal programs. Also by the pooled share (mean of the three plain shares). Usage: joint241.py. Written with Claude."""
import sys; sys.argv = sys.argv[:1]
from form241 import *
M3 = ("7b", "q3", "q35")
if __name__ == "__main__":
    rows = []
    for s in SETS:
        for t in E.M[s]:
            y = E.R[s][t]; a = V.answer(E.M[s][t]); ka = V.K(a); fav = {m: favourite(RAWS[m][s].get(t, [])) for m in M3}; chat = favourite(E.M[s][t]["c7"])[0]; pool = Counter()
            for m in M3: [pool.update({k: v / 3}) for k, v in shares(RAWS[m][s].get(t, []), max(len(RAWS[m][s].get(t, [])), 1)).items()]
            for k in {V.K(o) for o, _ in fav.values() if o is not None} - {ka}: rows.append(dict(s=s, t=t, n=sum(o is not None and V.K(o) == k for o, _ in fav.values()), chat=chat is not None and V.K(chat) == k, pool=pool[k], own=pool[ka], right=k == y, v87=ka == y, number=num(a)))
    def line(name, L): print(f"{name:58s} {len(L):3d} cases | other result right {sum(r['right'] for r in L):2d}, V87 right {sum(r['v87'] for r in L):2d}, neither {sum(not r['right'] and not r['v87'] for r in L):2d}", "|", " ".join(r["s"][0] + r["t"][5:] + ("+" if r["right"] else "-" if r["v87"] else "0") for r in L) if len(L) <= 24 else "")
    for s in SETS + ("both",):
        A = [r for r in rows if s in (r["s"], "both")]; print("==", s)
        for n in (1, 2, 3): line(f"favourite of {n} of the 3 plain models", [r for r in A if r["n"] == n])
        for n in (2, 3): line(f"  {n} plain models and the 7B's normal programs", [r for r in A if r["n"] == n and r["chat"]]); line(f"  {n} plain models, not a number", [r for r in A if r["n"] == n and not r["number"]])
        for lo, hi in ((0.2, 0.35), (0.35, 0.5), (0.5, 0.65), (0.65, 1.01)): line(f"pooled share {lo:.2f}-{min(hi, 1):.2f}", [r for r in A if lo <= r["pool"] < hi])
        line("pooled share larger than that of V87's answer by >= 0.3", [r for r in A if r["pool"] - r["own"] >= 0.3])
