"""E407: the small code model (Coder-7B) as a second reader of the quick comparisons of short descriptions (same prompts as Qwen3.5-9B, up to four differing calls). J7 = mean over the four answers of P(only the other result is correct) - P(only the present answer is correct).
Rule 1: separation of J7 alone on the labelled tasks (without the rule tasks) >= 0.80, then the practice set. Rule 2: J4 + P + J7 (weight 1, another model) at least +0.015 over J4 + P. Usage: DROP=... eval407.py [MODE...]. Written with Claude."""
import os, sys, json, math; MODES7 = sys.argv[1:] or ["orig"]; H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7); __file__ = f"{O7}/e396/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\":")[0], "count396", "exec"), globals())
import numpy as np
DROP9 = {f"MBPP/{x}" for x in "143 159 452 857 838".split()}; KEPT9 = set(json.load(open(f"{O7}/e308/kept308_form.json"))); Z = []
def fast(y, s): p, q = s[y], s[~y]; d = p[:, None] - q[None]; return ((d > 1e-9) + .5 * (abs(d) <= 1e-9)).mean()
for m in MODES7:
    A = {r["id"]: r["p"] for r in map(json.loads, open(f"{H7}/out407_{m}.jsonl"))}; K = json.load(open(f"{H7}/keys407_{m}.json")); V7 = {}
    for k, i in K.items():
        k0, o = k.rsplit("|", 1)
        if i in A: V7.setdefault(k0, []).extend((p["b"] - p["a"]) * (1 if o == "old first" else -1) for p in A[i])
    DU = json.load(open(f"{O7}/e405/dup_{m}.json")); J7 = {(k.split("|")[0], DU[k]["new"], DU[k]["old"]): sum(v) / len(v) for k, v in V7.items() if k in DU}; C4 = {(k.split("|")[0], c["new"], c["old"]): c for k, c in json.load(open(f"{O7}/v89nb/cache/comp_{m}_c4.json")).items()}; miss = 0
    for t, k, y, J, P, T, tot in rows(m):
        i = (t, D[m][k]["new"], D[m][k]["old"]); c = C4.get(i); j4 = signal(c, "J") if c else None
        if y == "neither" or (m == "orig" and t in BE) or (m == "short2" and (t not in KEPT9 or t in DROP9)): continue
        if i not in J7 or j4 is None: miss += 1; continue
        Z.append((m, t, y == "right", j4, P, J7[i]))
    print(m, len(J7), "comparisons read by Coder-7B;", miss, "missing")
y = np.array([z[2] for z in Z]); s = lambda i: np.array([lo(z[i]) for z in Z]); base = SAME * s(3) + s(4); new = base + s(5); print(f"{y.sum()} right, {(~y).sum()} wrong | J7 alone {fast(y, s(5)):.3f} | J4 {fast(y, s(3)):.3f} | P {fast(y, s(4)):.3f} | J4 + P {fast(y, base):.3f} | J4 + P + J7 {fast(y, new):.3f}")
print("rule 1:", "passed" if fast(y, s(5)) >= .80 else "not passed", "| rule 2:", "passed" if fast(y, new) - fast(y, base) >= .015 else "not passed"); print("right results:", " ".join(f"{z[1][5:]}{'o' if z[0] == 'orig' else ''}(J4 {z[3]:+.1f} P {z[4]:+.1f} J7 {z[5]:+.1f})" for z in Z if z[2]))
