"""E73 scoring: which output predictions make the best vote bonus? Paired draws on the corrected T=1.0 pools (E64),
8 samples per model, Seed-Coder votes x1.5 (E68). A group's score = weighted votes + mu x sum over predictors of the
share of that predictor's predictions equal to the group's output (summed over the test inputs).
Predictor files: outputs-26/pred26_<seed|c7>.jsonl (E42, used by V23) and outputs-30/pred30_<tag>.jsonl (E73).
Usage: sel30c.py   (scores every configuration whose files exist; appends to outputs-30/sel30c.log)
"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, random, statistics
from collections import Counter, defaultdict
from pathlib import Path
import sel30 as S

P = {"seed": S.ROOT / "outputs-26/pred26_seed.jsonl", "c7": S.ROOT / "outputs-26/pred26_c7.jsonl"}
for p in sorted((S.OUT).glob("pred30_*.jsonl")):
    P[p.stem[len("pred30_"):]] = p
PRED = {}
for k, p in P.items():
    d = defaultdict(dict)
    for rec in map(json.loads, open(p)):
        d[rec["task_id"]][rec["i"]] = rec["parsed"]
    PRED[k] = d


def acc(k, pools):
    """Share of predictions (all samples) equal to a correct output, over calls of tasks with a correct candidate."""
    hit = tot = 0
    for t, pool in pools.items():
        good = next((c[3] for c in pool["cands"] if c[4] and c[3]), None)
        if good is None:
            continue
        for i, ps in PRED[k].get(t, {}).items():
            if i < len(good):
                hit += sum(p == good[i] for p in ps); tot += len(ps)
    return hit / max(tot, 1)


def share(k, t, per):
    return sum(sum(p == per[i] for p in ps) / len(ps) for i, ps in PRED[k].get(t, {}).items() if ps and i < len(per))


def pick(t, cands, preds, mu, w_seed):
    live = [(i, c) for i, c in enumerate(cands) if c[2] is not None]
    if not live:
        return None
    score, first, per = defaultdict(float), {}, {}
    for i, c in live:
        score[c[2]] += w_seed if c[0] == "s" else 1.0
        first.setdefault(c[2], i); per[c[2]] = c[3]
    if mu and len(score) > 1:
        for o in score:
            score[o] += mu * sum(share(k, t, per[o]) for k in preds)
    return max(score, key=lambda o: (score[o], -first[o]))


def evaluate(pools, d, preds, mu, w_seed, pt):
    tot = 0
    for t, pool in pools.items():
        cands = d[t]
        if not pool["inputs"]:
            ok = cands[0][4]
        else:
            o = pick(t, cands, preds, mu, w_seed)
            ok = cands[0][4] if o is None else o in S.correct_outputs(pool)
        tot += ok; pt[t] += ok
    return tot


if __name__ == "__main__":
    pools = S.build_pools(S.SEED_T1, S.C7_T1)
    rng = random.Random(2026)
    draws = [{t: S.draw(p, 8, rng) for t, p in pools.items()} for _ in range(300)]
    L = ["E73 output-prediction variants (T=1.0 pools, 8 samples per model, 300 paired draws, 131 tasks)",
         "prediction accuracy (share of predictions equal to the correct output): " +
         ", ".join(f"{k} {acc(k, pools):.1%}" for k in PRED)]
    # (label, predictors, mu, Seed weight); the baseline is V21's plain vote.
    configs = [("V21 plain vote", [], 0, 1.0), ("seed x1.5, no prediction", [], 0, 1.5),
               ("V24: seed x1.5 + V23 predictions mu=2", ["seed", "c7"], 2, 1.5)]
    have = set(PRED)
    extra = {
        "more samples (1+9, new seed)": ["seed-s10", "c7-s10"],
        "V23 + more samples (15 per call)": ["seed", "c7", "seed-s10", "c7-s10"],
        "step-by-step (CoT) only": ["seed-cot", "c7-cot"],
        "V23 + CoT": ["seed", "c7", "seed-cot", "c7-cot"],
        "V23 + Qwen3.5-9B": ["seed", "c7", "q35"], "V23 + Qwen3.5-9B CoT": ["seed", "c7", "q35-cot"],
        "V23 + GLM-4-9B": ["seed", "c7", "glm4"], "V23 + Yi-Coder-9B": ["seed", "c7", "yi9"],
        "Seed predictions only": ["seed"], "7B predictions only": ["c7"],
    }
    for label, preds in extra.items():
        if set(preds) <= have:
            configs.append((label, preds, None, 1.5))
    rows = []
    for label, preds, mu, ws in configs:
        for m in ([mu] if mu is not None else [1, 2, 3]):
            # Scale mu by 2 / (number of predictors) so that the total bonus weight matches V23's two predictors.
            mm = m * (2 / len(preds)) if (mu is None and preds) else m
            rows.append((f"{label}" + (f" mu={m}" if mu is None else ""), preds, mm, ws))
    pt = {}; res = {}
    for label, preds, mm, ws in rows:
        pt[label] = Counter()
        res[label] = [evaluate(pools, d, preds, mm, ws, pt[label]) for d in draws]
    base = res["V21 plain vote"]; v24 = res["V24: seed x1.5 + V23 predictions mu=2"]
    L.append(f"{'configuration':52s} {'mean':>7s} {'vs V21':>7s} {'vs V24':>7s} {'task-se':>7s} {'draws +/- vs V24':>17s}")
    for label, xs in res.items():
        d21 = [u - v for u, v in zip(xs, base)]; d24 = [u - v for u, v in zip(xs, v24)]
        gain = [(pt[label][t] - pt["V24: seed x1.5 + V23 predictions mu=2"][t]) / len(draws) for t in pools]
        L.append(f"{label:52s} {statistics.mean(xs):7.2f} {statistics.mean(d21):+7.2f} {statistics.mean(d24):+7.2f} "
                 f"{statistics.pstdev(gain) * len(gain) ** .5:7.2f} {sum(x > 0 for x in d24):8d}/{sum(x < 0 for x in d24):<8d}")
    print("\n".join(L))
    with open(S.OUT / "sel30c.log", "a") as f:
        f.write("\n".join(L) + "\n\n")
