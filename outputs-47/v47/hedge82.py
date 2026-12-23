"""If Kaggle keeps the better of two chosen files on the private part, which general vote variant is the best second file next to V80?
For each variant: validation score, changed answers on validation and test, and the simulated gain of the maximum over V80 alone. Written with Claude."""
import csv, json, random
import try73 as T, style79 as S
V = {t: e for t, e in json.load(open("../v77/pool_val.json")).items() if e.get("ref")}; P = json.load(open("../v77/pool_test.json"))
ids = {r["task_id"].split("/")[-1]: r["task_id"] for r in csv.DictReader(open("../submission-v80.csv"))}
P = {k.split("/")[-1]: e for k, e in P.items() if k.split("/")[-1] in ids}
def rep(e, a, b, c):
    e = dict(e); e["c7"] = [x for x in e.get("c7", []) for _ in range(a)]; e["q3"] = [x for x in e.get("q3", []) for _ in range(b)]; e["q35"] = [x for x in e.get("q35", []) for _ in range(c)]; return e
def alone(e, s): return {k: v for k, v in e.items() if k == s}
KK = lambda w: None if w is None else T.K(json.loads(w))
def only7(e):
    w, _ = T.winner([("" if b else k, 1) for k, b, *_ in e["c7"]]); return w
orig = {k: S.original(S.D(S.test[t])) > 0 for k, t in ids.items()}
VAR = {"7B x1.5": lambda e, o: T.base76(rep(e, 3, 2, 2))[0], "7B x2": lambda e, o: T.base76(rep(e, 2, 1, 1))[0], "7B x3": lambda e, o: T.base76(rep(e, 3, 1, 1))[0],
       "7B x2, original wording": lambda e, o: T.base76(rep(e, 2, 1, 1) if o else e)[0], "7B x3, original wording": lambda e, o: T.base76(rep(e, 3, 1, 1) if o else e)[0],
       "thinking models x2": lambda e, o: T.base76(rep(e, 1, 2, 2))[0], "Qwen3.5-9B x2": lambda e, o: T.base76(rep(e, 1, 1, 2))[0], "7B alone": lambda e, o: only7(e)}
ref = lambda e: T.K(e["ref"]) if not isinstance(e["ref"], str) else T.K(json.loads(e["ref"]))
B = {t: KK(T.base76(e)[0]) for t, e in V.items()}; BT = {t: KK(T.base76(e)[0]) for t, e in P.items()}
print("V77 on validation", sum(B[t] == ref(e) for t, e in V.items()), "of", len(V)); random.seed(0)
for n, f in VAR.items():
    A = {t: KK(f(e, True)) for t, e in V.items()}; ch = [t for t in V if A[t] != B[t]]
    win = [t[5:] for t in ch if A[t] == ref(V[t])]; lose = [t[5:] for t in ch if B[t] == ref(V[t])]
    ct = [t for t in P if KK(f(P[t], orig[t])) != BT[t]]; m = len(ch) + 2; pw, pl = (len(win) + .5) / m, (len(lose) + .5) / m
    sim = []
    for _ in range(20000):
        d = 0
        for _ in range(sum(random.random() < 2 / 3 for _ in ct)):
            u = random.random(); d += 1 if u < pw else -1 if u < pw + pl else 0
        sim.append(d)
    print(f"{n:26s} validation {sum(A[t] == ref(V[t]) for t in V)} (+{win} -{lose}, {len(ch)} changed) | test {len(ct)} changed, private vs V80 {sum(sim)/len(sim):+.1f} tasks, P(better) {sum(x > 0 for x in sim)/len(sim):.0%}, best of two {sum(max(x, 0) for x in sim)/len(sim)*.0025:+.4f}")
    if len(ct) < 25: print("      ", " ".join(ct))
