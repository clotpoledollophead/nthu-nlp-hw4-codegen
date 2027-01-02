"""What do the models lack? Every labelled task that V87's vote gets wrong (real reference results): description, right result, V87's result, and the share of right results in every kind of program.
Usage: lack241.py. Written with Claude."""
import re, sys; sys.argv = sys.argv[:1]
from form241 import *
cut = lambda x, n=130: x if len(x) <= n else x[:n - 3] + "..."
if __name__ == "__main__":
    REF = {t: json.loads(v) if isinstance(v, str) else v for t, v in json.load(open(O / "e209/ref.json")).items()}; wrong = {}; S_ = {}
    for s in SETS:
        for t in E.M[s]:
            y = E.R[s][t]; m = E.M[s][t]; f = lambda L: sum(V.K(o) == y for o in L if o) / max(len(L), 1); S_[s, t] = {"7B": f(m["c7"]), "q3": f(m["q3first"]), "q3 repaired": f(m["q3"]), "q35": f(m["q35"]), **{"plain " + x: f(RAWS[x][s].get(t, [])) for x in ("7b", "q3", "q35")}}
            a = V.answer(m); wrong.setdefault(t, {})[s] = a if V.K(a) != y else None
    W = [t for t in wrong if any(v is not None for v in wrong[t].values())]; print(len(W), "tasks wrong in at least one wording; original", sum(wrong[t]["orig"] is not None for t in W), "reworded", sum(wrong[t]["style"] is not None for t in W))
    for t in sorted(W, key=lambda t: int(t[5:])):
        d = lambda s: cut(" ".join(Q3.ROWS[s][t]["prompt"].split(chr(10) + chr(10) + "Implement")[0].split()), 330); print(f"--- {t[5:]} orig: {d('orig')}"); r = REF[t]
        if wrong[t]["style"] is not None: print(f"       reworded: {d('style')}")
        a = wrong[t]["orig"] if wrong[t]["orig"] is not None else wrong[t]["style"]; i = next((i for i, (x, y) in enumerate(zip(a, r)) if V.K([x]) != V.K([y])), 0) if a else 0
        print(f"       {cut(Q3.ROWS['orig'][t]['inputs'][i], 110)} | right {cut(json.dumps(r[i]))} | V87 {cut(json.dumps(a[i])) if a else '-'} | {kind(a, r)}{' number' if num(r) else ''} | wrong in: {' '.join(s for s in SETS if wrong[t][s] is not None)}")
        for s in SETS: print(f"       share right, {s:5s}: " + " ".join(f"{k} {v:.2f}" for k, v in S_[s, t].items()))
