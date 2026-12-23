"""V82 = V80 with Ornith's answers in the place of Qwen3.5-9B's: the votes before search and checks, and where Ornith alone firmly disagrees with V80. Written with Claude."""
import csv, json
from collections import Counter
import style79 as S, try73 as T
F = {r["task_id"].split("/")[-1]: json.loads(r["outputs"]) for r in csv.DictReader(open("../submission-v80.csv"))}
P = {k.split("/")[-1]: e for k, e in json.load(open("../v77/pool_test.json")).items()}
O = {k.split("/")[-1]: v for k, v in json.load(open("../v82/ornt.json")).items()}
R = {k.split("/")[-1]: v for k, v in S.test.items()}; KK = lambda w: None if w is None else T.K(json.loads(w))
d = lambda t: S.D(R[t])[17:300].replace("\n", " ")
print("== the vote with Ornith instead of Qwen3.5-9B against the vote with Qwen3.5-9B")
for t in F:
    e = P[t]; n = dict(e, q35=[[k, b, False] for k, b in zip(O[t], [False] * 4)]); a, ca = T.base76(e); b, cb = T.base76(n)
    if KK(a) != KK(b): print(f"  {t} {d(t)[:200]}\n     calls {str(R[t]['inputs'])[:160]}\n     Qwen3.5 vote {a[:150]}  {sorted(ca.values(), reverse=True)[:3]}\n     Ornith vote  {b[:150]}  {sorted(cb.values(), reverse=True)[:3]}\n     V80 {json.dumps(F[t])[:150]}")
print("== at least 3 of Ornith's 4 answers agree on something else than V80")
n = 0
for t in F:
    c = Counter(KK(k) for k in O[t] if k)
    if not c: print("  no usable answer:", t, d(t)[:120]); continue
    k, m = c.most_common(1)[0]
    if m >= 3 and k != T.K(F[t]):
        n += 1; e = P[t]; sh = {s: sum(bool(x) and KK(x) == k for x, *_ in e.get(s, [])) for s in ("c7", "q3", "q35")}; sv = {s: sum(bool(x) and KK(x) == T.K(F[t]) for x, *_ in e.get(s, [])) for s in ("c7", "q3", "q35")}
        print(f"  {t} [{m}/4] {'orig' if S.original(S.D(R[t])) > 0 else 'reworded'} {d(t)[:230]}\n     calls {str(R[t]['inputs'])[:170]}\n     V80    {json.dumps(F[t])[:170]} {sv}\n     Ornith {k[:170]} {sh}")
print(n, "tasks")
