"""Labelled tasks: who is right, the reasoning models or the 7B's plain completions, split by the kind of answer (all outputs numbers or booleans / anything else)? Then V88's learned vote with one weight
vector per kind, with the vote only on one kind, and with V87's agreement rule. One task (both wordings) left out at a time. Usage: kind241.py. Written with Claude."""
from eval241 import *
import json as J
from agree241 import table
LT = average([LET[m]["many_MS"] for m in ("7b", "q3", "q35")]); import agree241; agree241.LT = LT
def scalar(k):
    """True if every output of a result is a number or a boolean."""
    v = J.loads(k) if isinstance(k, str) else k
    return all(isinstance(x, (int, float, bool)) for x in v)
def dec(o): return all(isinstance(x, (int, float, bool)) for x in o)
if __name__ == "__main__":
    R = table("vote"); K = {}
    for (s, t) in R: q = C.OPT[s][t]["options"]; b = list(base(s, t).values()); lead = max(range(len(q)), key=lambda i: b[2].get(V.K(q[i]), 0) + b[3].get(V.K(q[i]), 0)); K[s, t] = "number" if dec(q[lead]) else "other"
    lab = {k: v for k, v in R.items() if k[0] != "known" and v[2] is not None}
    for s in SETS:
        for kind in ("number", "other"):
            A = {k: v for k, v in R.items() if k[0] == s and K[k] == kind}; P_ = {}
            for k, (keys, X, y, h) in A.items(): P_[k] = {"7B": int(np.argmax(X[:, 0])), "Qwen3-8B": int(np.argmax(X[:, 1])), "Qwen3.5-9B": int(np.argmax(X[:, 3])), "reasoning": int(np.argmax(X[:, 2] ** 2 + X[:, 3] ** 2)), "plain": int(np.argmax(X[:, 4])), "letters": int(np.argmax(X[:, 5])), "7B+plain": int(np.argmax(X[:, 0] ** 2 + X[:, 4] ** 2))}
            n = {m: sum(P_[k][m] == A[k][2] for k in A) for m in next(iter(P_.values()))}; c = [k for k in A if P_[k]["reasoning"] != P_[k]["plain"]]; print(f"{s:5s} {kind:6s}: {len(A):2d} disputed tasks, right answer among the options {sum(v[2] is not None for v in A.values())} | right: {n} | reasoning and plain differ on {len(c)}: reasoning right {sum(P_[k]['reasoning'] == A[k][2] for k in c)}, plain right {sum(P_[k]['plain'] == A[k][2] for k in c)}")
    pen = [1.0] * 5 + [0.05]
    def cv(split, rule):
        """split: '' one weight vector | 'kind' one per kind; rule: function (k, h, i) -> index of the answer."""
        ok, loss = {}, {}
        for t in {t for _, t in lab}:
            V_ = {kd: fit2([(v[1], v[2]) for k, v in lab.items() if k[1] != t and (not split or K[k] == kd)], pen)[0] for kd in (("number", "other") if split else ("all",))}
            for s in SETS:
                if (s, t) in lab: keys, X, y, h = lab[s, t]; v = V_[K[s, t] if split else "all"]; ok[s, t] = int(rule((s, t), h, int(np.argmax(X @ v))) == y); loss[s, t] = nll(X, y, v)
        return ok, loss
    for name, split, rule in (("V88", "", lambda k, h, i: i), ("agreement rule", "", lambda k, h, i: i if h is None else h), ("agreement rule for numbers only", "", lambda k, h, i: h if h is not None and K[k] == "number" else i), ("weights per kind", "kind", lambda k, h, i: i), ("weights per kind + agreement for numbers", "kind", lambda k, h, i: h if h is not None and K[k] == "number" else i)):
        ok, loss = cv(split, rule); T = total(ok); print(f"{name:42s} {T['orig']} + {T['style']} = {sum(T.values())} | loss {np.mean(list(loss.values())):.3f}")
    for kd in ("number", "other"): print("weights", kd, fit2([(v[1], v[2]) for k, v in lab.items() if K[k] == kd], pen)[0].round(2).tolist())
