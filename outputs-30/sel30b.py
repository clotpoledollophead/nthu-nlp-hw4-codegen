"""E68b: V23's output-prediction bonus (E42) and Seed weighting, re-checked on the corrected pools with paired draws.
Each output group gets mu * (ps_seed + ps_c7) extra votes, where ps_<model> = sum over the test inputs of the share
of the model's 5 predicted return values (outputs-26/pred26_<model>.jsonl, predicted from the description alone)
that equal the group's output. V23 used mu = 2 with unweighted votes.
Usage: sel30b.py [--seed-tags ..] [--c7-tags ..] [--n 8] [--label ..]
"""
# Generative AI usage: written with help from Claude (Anthropic).
import argparse, json, random, statistics
from collections import Counter, defaultdict
import sel30 as S

PRED = {}
for m in ("seed", "c7"):
    d = defaultdict(dict)
    for rec in map(json.loads, open(S.ROOT / f"outputs-26/pred26_{m}.jsonl")):
        d[rec["task_id"]][rec["i"]] = rec["parsed"]
    PRED[m] = d


def ps(t, per, m):
    return sum(sum(p == per[i] for p in preds) / len(preds) for i, preds in PRED[m].get(t, {}).items() if i < len(per))


def pick(t, cands, w_seed=1.0, mu=0.0):
    live = [(i, c) for i, c in enumerate(cands) if c[2] is not None]
    if not live:
        return None
    score, first, per = defaultdict(float), {}, {}
    for i, c in live:
        score[c[2]] += w_seed if c[0] == "s" else 1.0
        first.setdefault(c[2], i); per[c[2]] = c[3]
    if mu:
        for o in score:
            score[o] += mu * (ps(t, per[o], "seed") + ps(t, per[o], "c7"))
    return max(score, key=lambda o: (score[o], -first[o]))


def evaluate(pools, rule, d, pt):
    tot = 0
    for t, pool in pools.items():
        cands = d[t]
        if not pool["inputs"]:
            ok = cands[0][4]
        else:
            o = pick(t, cands, **rule)
            ok = cands[0][4] if o is None else o in S.correct_outputs(pool)
        tot += ok; pt[t] += ok
    return tot


RULES = {"plurality (V21)": {}, "seed x1.5": dict(w_seed=1.5), "seed x2": dict(w_seed=2),
         "pred mu=1": dict(mu=1), "pred mu=2 (V23)": dict(mu=2), "pred mu=3": dict(mu=3),
         "seed x1.5 + pred mu=1": dict(w_seed=1.5, mu=1), "seed x1.5 + pred mu=2": dict(w_seed=1.5, mu=2),
         "seed x2 + pred mu=1": dict(w_seed=2, mu=1), "seed x2 + pred mu=2": dict(w_seed=2, mu=2)}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed-tags", default=",".join(S.SEED_T1)); ap.add_argument("--c7-tags", default=",".join(S.C7_T1))
    ap.add_argument("--n", type=int, default=8); ap.add_argument("--draws", type=int, default=300)
    ap.add_argument("--label", default="T1.0")
    a = ap.parse_args()
    pools = S.build_pools(a.seed_tags.split(","), a.c7_tags.split(","))
    rng = random.Random(2026)
    draws = [{t: S.draw(p, a.n, rng) for t, p in pools.items()} for _ in range(a.draws)]
    pt = {k: Counter() for k in RULES}
    res = {k: [evaluate(pools, r, d, pt[k]) for d in draws] for k, r in RULES.items()}
    base = res["plurality (V21)"]
    L = [f"E68b output-prediction bonus, pools {a.label}, n={a.n}, {a.draws} paired draws",
         f"{'rule':26s} {'mean':>7s} {'diff':>6s} {'se':>5s} {'task-se':>7s} {'better/worse draws':>19s}"]
    for k, xs in res.items():
        d = [u - v for u, v in zip(xs, base)]
        gain = [(pt[k][t] - pt["plurality (V21)"][t]) / a.draws for t in pools]
        L.append(f"{k:26s} {statistics.mean(xs):7.2f} {statistics.mean(d):+6.2f} {statistics.pstdev(d) / len(d) ** .5:5.2f} "
                 f"{statistics.pstdev(gain) * len(gain) ** .5:7.2f} {sum(x > 0 for x in d):9d}/{sum(x < 0 for x in d):<9d}")
    print("\n".join(L))
    with open(S.OUT / "sel30b.log", "a") as f:
        f.write("\n".join(L) + "\n\n")
