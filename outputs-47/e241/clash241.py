"""Labelled tasks where the reasoning models agree (Qwen3-8B and Qwen3.5-9B: at least 3 of 4 programs each on one result) but plain completions favour another result: who is right? Usage: clash241.py. Written with Claude."""
from eval241 import *
if __name__ == "__main__":
    for s in SETS:
        rows = []
        for t in Q3.POOL[s]:
            b = list(base(s, t).values()); y = Q3.RIGHT[s][t]; top = lambda d: max(d, key=d.get) if d else None; a, c = top(b[1]), top(b[3])
            if a is None or a != c or b[1][a] < 0.75 or b[3][c] < 0.75: continue
            P_ = {m: shares(RAWS[m][s].get(t, []), max(len(RAWS[m][s].get(t, [])), 1)) for m in RAWS}; P_["7b chat"] = b[0]; P_["seed chat"] = CHAT.get((s, t), {}); q = {m: top(d) for m, d in P_.items()}; rows.append((t, a == y, {m: (q[m] == a, q[m] == y, round(P_[m].get(q[m], 0), 2)) for m in q}))
        print(f"{s}: reasoning models agree on {len(rows)} tasks, right on {sum(r[1] for r in rows)}")
        for m in list(rows[0][2]): L_ = [(r[1], *r[2][m]) for r in rows if not r[2][m][0]]; print(f"   {m:10s} differs on {len(L_):2d}: it is right {sum(x[2] for x in L_)}, the reasoning models {sum(x[0] for x in L_)} | with a share of at least 0.6: {sum(x[3] >= 0.6 for x in L_)}, right {sum(x[2] for x in L_ if x[3] >= 0.6)}, reasoning {sum(x[0] for x in L_ if x[3] >= 0.6)}")
        for ms in (("7b", "seed"), ("7b", "seed", "7b chat"), ("7b", "seed", "7b chat", "seed chat")):
            L_ = [r for r in rows if not any(r[2][m][0] for m in ms)]; print(f"   all of {ms} differ on {len(L_)}: tasks {[(r[0][5:], 'reasoning right' if r[1] else 'plain right' if r[2]['7b'][1] or r[2]['seed'][1] else 'neither') for r in L_]}")
