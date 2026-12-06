"""E74 step 3: score candidates generated on the test-style (rewritten) 131 tasks.
Pools (outputs-21/raw-21_<tag>.jsonl, 2 sets of 1 greedy + 8 samples per model, T=1.0):
  A = rewritten task descriptions, original few-shot descriptions
  B = rewritten task descriptions and rewritten few-shot descriptions (test-style examples)
Rules (paired draws of 8 samples per model, 300 draws):
  plain         V21's plurality vote (Seed greedy first)
  seed x1.5     Seed-Coder answers count 1.5 votes
  type          dataset-inspired: test descriptions often name the return type ("return a list", "a string",
                "True if ..."). If the description names one, only output groups whose every value has that type
                compete (when at least one such group exists)
Usage: sel31.py
"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, random, re, statistics, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, "/home/S115065538/nthu-nlp-hw4-codegen/outputs-30")
import sel30 as S

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
RW = json.loads((ROOT / "outputs-31/rewrites31.json").read_text())

TYPE_PATTERNS = [  # (python type name, regex on the description); first match wins
    ("bool", r"\b(return|returns|returning)\b[^.]*\b(true|false|boolean|bool)\b"),
    ("list", r"\b(return|returns|returning)\b[^.]*\b(list|tuple|array)\b"),
    ("dict", r"\b(return|returns|returning)\b[^.]*\b(dictionary|dict)\b"),
    ("str", r"\b(return|returns|returning)\b[^.]*\b(string|str)\b"),
    ("number", r"\b(return|returns|returning)\b[^.]*\b(integer|int|float|number|count|sum)\b"),
]


def expected_type(desc):
    d = desc.lower()
    for name, pat in TYPE_PATTERNS:
        if re.search(pat, d):
            return name
    return None


def kind(v):
    if isinstance(v, bool):
        return "bool"
    if isinstance(v, (int, float)):
        return "number"
    return {list: "list", str: "str", dict: "dict"}.get(type(v), "other")


def pick(cands, w_seed=1.0, want=None):
    live = [(i, c) for i, c in enumerate(cands) if c[2] is not None]
    if want:
        typed = [(i, c) for i, c in live if all(kind(json.loads(v)) == want for v in c[3])]
        live = typed or live
    if not live:
        return None
    score, first = Counter(), {}
    for i, c in live:
        score[c[2]] += w_seed if c[0] == "s" else 1.0
        first.setdefault(c[2], i)
    return max(score, key=lambda o: (score[o], -first[o]))


def run(pools, draws, w_seed, use_type, pt):
    tot = 0
    for t, pool in pools.items():
        cands = draws[t]
        if not pool["inputs"]:
            ok = cands[0][4]
        else:
            o = pick(cands, w_seed, expected_type(RW.get(t, "")) if use_type else None)
            ok = cands[0][4] if o is None else o in S.correct_outputs(pool)
        tot += ok; pt[t] += ok
    return tot


def single(tags):
    sc = [json.loads((S.O21 / f"results-21_{t}.json").read_text())["score"]["all"] for t in tags]
    return {k: statistics.mean(s[k] for s in sc) for k in ("greedy", "vote", "coverage", "pass_at_1")}


if __name__ == "__main__":
    L = ["E74 test-style (rewritten) descriptions, 131 tasks, 300 paired draws, 8 samples per model"]
    typed = sum(expected_type(d) is not None for d in RW.values())
    L.append(f"descriptions naming a return type (type rule active): {typed}/{len(RW)}")
    L.append("single models (mean of 2 sets): greedy / vote / coverage / pass@1")
    for v in ("A", "B"):
        for m in ("seed-coder-8b", "coder-7b"):
            s = single([f"{m}-rw{v}-s0", f"{m}-rw{v}-s1"])
            L.append(f"  {v} {m:14s} {s['greedy']:5.1f} {s['vote']:6.1f} {s['coverage']:6.1f} {100 * s['pass_at_1']:5.1f}%")
    res = {}
    for v in ("A", "B"):
        pools = S.build_pools([f"seed-coder-8b-rw{v}-s0", f"seed-coder-8b-rw{v}-s1"], [f"coder-7b-rw{v}-s0", f"coder-7b-rw{v}-s1"])
        rng = random.Random(2026)
        draws = [{t: S.draw(p, 8, rng) for t, p in pools.items()} for _ in range(300)]
        for name, ws, ty in (("plain", 1.0, False), ("seed x1.5", 1.5, False), ("type", 1.0, True), ("seed x1.5 + type", 1.5, True)):
            pt = Counter(); res[(v, name)] = ([run(pools, d, ws, ty, pt) for d in draws], pt, len(pools))
    L.append(f"{'pool | rule':28s} {'mean':>7s} {'vs plain':>8s} {'task-se':>7s} {'+/- draws':>10s}")
    for (v, name), (xs, pt, n) in res.items():
        b, bpt, _ = res[(v, "plain")]
        d = [x - y for x, y in zip(xs, b)]
        gain = [(pt[t] - bpt[t]) / 300 for t in bpt]
        L.append(f"{v} | {name:23s} {statistics.mean(xs):7.2f} {statistics.mean(d):+8.2f} "
                 f"{statistics.pstdev(gain) * len(gain) ** .5:7.2f} {sum(x > 0 for x in d):4d}/{sum(x < 0 for x in d):<4d}  (n={n})")
    xa, xb = res[("A", "plain")][0], res[("B", "plain")][0]
    L.append(f"B (test-style shots) vs A (original shots), plain vote: {statistics.mean(xb) - statistics.mean(xa):+.2f}")
    print("\n".join(L)); (ROOT / "outputs-31/sel31.log").write_text("\n".join(L) + "\n")
