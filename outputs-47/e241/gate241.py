"""Where may V88's learned vote replace V87's answer? Everywhere (V88), only where V87's agreement rule does not hold (fewer than 7 of the 8 reasoning programs agree), only for answers that are not just
numbers or booleans, or only where both are true. Labelled tasks, one task (both wordings) left out at a time. Usage: gate241.py. Written with Claude."""
from eval241 import *
import agree241 as A2
LT = average([LET[m]["many_MS"] for m in ("7b", "q3", "q35")]); A2.LT = LT
num = lambda o: o is not None and all(isinstance(x, (int, float, bool)) for x in o)
if __name__ == "__main__":
    R = A2.table("vote"); pen = [1.0] * 5 + [0.05]; lab = {k: v for k, v in R.items() if k[0] != "known" and v[2] is not None}; W = {t: fit2([(v[1], v[2]) for k, v in lab.items() if k[1] != t], pen)[0] for t in {t for s, t in R if s != "known"}}; w = fit2([(v[1], v[2]) for v in lab.values()], pen)[0]
    base87 = {(s, t): V.answer(E.M[s][t]) for s in SETS for t in E.M[s]}; right = {(s, t): E.R[s][t] for s in SETS for t in E.M[s]}; V88 = {}
    for (s, t), a in base87.items(): V88[s, t] = V.K(a) if (s, t) not in R else R[s, t][0][int(np.argmax(R[s, t][1] @ W[t]))]
    rules = {"V87": lambda k: False, "V88 (everywhere)": lambda k: True, "A: agreement rule keeps V87": lambda k: k in R and R[k][3] is None, "B: numbers keep V87": lambda k: not num(base87[k]), "C: both keep V87": lambda k: k in R and R[k][3] is None and not num(base87[k])}
    for n, use in rules.items():
        ans = {k: V88[k] if use(k) else V.K(a) for k, a in base87.items()}; ok = {k for k in ans if ans[k] == right[k]}; b = {k for k, a in base87.items() if V.K(a) == right[k]}; ch = [k for k in ans if ans[k] != V.K(base87[k])]
        print(f"{n:30s} " + " + ".join(str(sum(k[0] == s for k in ok)) for s in SETS), f"= {len(ok)} | changes {len(ch)}: better {' '.join(k[0][0] + k[1][5:] for k in ok - b) or '-'} | worse {' '.join(k[0][0] + k[1][5:] for k in b - ok) or '-'}")
