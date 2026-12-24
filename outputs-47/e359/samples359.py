"""How much would more programs of the reasoning models help? Vote (7B 1, both reasoning models 10 each, scaled to four programs) with only k of the saved programs per reasoning model, drawn at random; share of tasks whose voted result is right, and share of tasks where at least one program is right."""
import json, os, random, sys
os.environ["TAG"] = "_n92"; sys.argv = ["x"]; sys.path.insert(0, "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v89nb"); from score89 import *
E = "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47/e340/programs_%s.json"; rng = random.Random(1); ROUNDS = 200
def run(m, good, tasks):
    D = json.load(open(E % m)); P = {}
    for t in tasks:
        if t not in D: continue
        P[t] = {s: [r for r, by in D[t]["results"].items() for _ in range(sum(by.get(s, {}).values()))] for s in ("c7", "q3", "q35")}
    print(m, len(P), "tasks; mean programs per task:", {s: round(mean([len(x[s]) for x in P.values()]), 1) for s in ("c7", "q3", "q35")})
    for k in (1, 2, 3, 4):
        a, b = [], []
        for _ in range(ROUNDS if k < 4 else 20):
            n = c = 0
            for t, x in P.items():
                S = {}
                for r in x["c7"]: S[r] = S.get(r, 0) + 1
                new = []
                for s in ("q3", "q35"):
                    d = rng.sample(x[s], min(k, len(x[s])))
                    for r in d: S[r] = S.get(r, 0) + 40 / k; new.append(r)
                if S:
                    top = max(S.values()); w = rng.choice([r for r, v in S.items() if v == top]); n += good(t, w)
                c += any(good(t, r) for r in new)
            a.append(n); b.append(c)
        print(f"  {k} programs per reasoning model: vote right {mean(a):.1f}, at least one reasoning program right {mean(b):.1f}")
for m in ("orig", "style"): R = {t: V.K(x["ref"]) for t, x in L[m].items()}; run(m, lambda t, r: r == R[t], list(R))
run("test", lambda t, r: r in OK[t], list(READ))
