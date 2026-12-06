"""E75: does adding structured chain-of-thought (SCoT, Li et al., TOSEM 2025) candidates help V21's vote?
Paired comparison on the 131 labelled tasks (dev 31 + 100 non-shot train), 300 draws.
Each draw = V21's candidate set (Seed greedy, 7B greedy, 8 samples per model from the original-prompt pools).
A task is "low agreement" when the biggest output group has at most LOW of the 18 candidates (2/3 of the
test errors are there, E65). Rules (V21's candidates always come first, so they win ties):
  v21            plain vote on the 18 candidates
  +orig16 low    low-agreement tasks: add 8 more original-prompt samples per model (control: more samples)
  +scot16 low    low-agreement tasks: add 8 SCoT samples per model
  +scot18 low    same, plus the 2 SCoT greedy answers
  +scot16 all    every task gets the 16 SCoT samples
  scot only      SCoT candidates alone (greedy + 8 samples per model), for reference
  mix: 7B scot   Seed-Coder original prompt + Coder-7B with the new style (greedy + 8), on all / low-agreement tasks
The other reasoning styles (plan, cgo, tdp, mot) are compared the same way ("scot" in the rule names = that style).
Usage: sel32.py [--reason scot|plan|cgo|tdp|mot] [--low 8]
"""
# Generative AI usage: written with help from Claude (Anthropic).
import argparse, json, random, statistics, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, "/home/S115065538/nthu-nlp-hw4-codegen/outputs-30")
import sel30 as S

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen"); OUT = ROOT / "outputs-32"
ap = argparse.ArgumentParser(); ap.add_argument("--low", type=int, default=8)
ap.add_argument("--reason", default="scot", help="scot (E75), plan (E76), cgo (E77), tdp (E78) or mot (E79)")
args = ap.parse_args(); R = args.reason

base = S.build_pools(S.SEED_T1, S.C7_T1)
scot = S.build_pools([f"seed-coder-8b-{R}-s0", f"seed-coder-8b-{R}-s1"], [f"coder-7b-{R}-s0", f"coder-7b-{R}-s1"])
tasks = [t for t in base if t in scot]


def split(pool):
    c = pool["cands"]
    return ([x for x in c if x[1]], [x for x in c if not x[1] and x[0] == "s"], [x for x in c if not x[1] and x[0] == "c"])


def top_count(cands):
    n = Counter(c[2] for c in cands if c[2] is not None)
    return max(n.values()) if n else 0


def judge(t, cands):
    if not base[t]["inputs"]:
        return cands[0][4]
    o = S.pick(cands)
    return False if o is None else o in (S.correct_outputs(base[t]) | S.correct_outputs(scot[t]))


RULES = ["v21", "+orig16 low", "+scot16 low", "+scot18 low", "+scot16 all", "scot only", "mix: 7B scot", "mix: 7B scot low"]
rng = random.Random(2026)
res = {r: [] for r in RULES}; per = {r: Counter() for r in RULES}; nlow = []
for _ in range(300):
    tot = Counter(); low = 0
    for t in tasks:
        bg, bs, bc = split(base[t]); sg, ss, sc = split(scot[t])
        ps, pc = rng.sample(bs, 16), rng.sample(bc, 16)
        d = bg + ps[:8] + pc[:8]
        extra_orig = ps[8:] + pc[8:]
        extra_scot = rng.sample(ss, 8) + rng.sample(sc, 8)
        is_low = top_count(d) <= args.low
        low += is_low
        sets = {"v21": d,
                "+orig16 low": d + extra_orig if is_low else d,
                "+scot16 low": d + extra_scot if is_low else d,
                "+scot18 low": d + sg + extra_scot if is_low else d,
                "+scot16 all": d + extra_scot,
                "scot only": sg + extra_scot}
        # Seed-Coder keeps the original prompt; Coder-7B's greedy answer and 8 samples come from the new style
        # (on every task, or only on low-agreement tasks)
        mix = [bg[0], sg[1]] + ps[:8] + extra_scot[8:]
        sets["mix: 7B scot"] = mix
        sets["mix: 7B scot low"] = mix if is_low else d
        for r, cands in sets.items():
            ok = judge(t, cands); tot[r] += ok; per[r][t] += ok
    for r in RULES:
        res[r].append(tot[r])
    nlow.append(low)

cov = lambda pools, t: any(c[4] for c in pools[t]["cands"])
L = [f"{R} candidates (E75-E78), {len(tasks)} tasks, 300 paired draws, low agreement = top group <= {args.low}/18 "
     f"(mean {statistics.mean(nlow):.1f} tasks per draw)"]
L.append("single models (mean of 2 SCoT sets): greedy / vote / coverage / pass@1   [V21 prompt: Seed 102.3 vote, 7B 94.0]")
for m in ("seed-coder-8b", "coder-7b"):
    sc = [json.loads((S.O21 / f"results-21_{m}-{R}-s{k}.json").read_text())["score"]["all"] for k in (0, 1)]
    L.append(f"  {m:14s} " + " ".join(f"{statistics.mean(x[k] for x in sc):6.1f}" for k in ("greedy", "vote", "coverage"))
             + f" {100 * statistics.mean(x['pass_at_1'] for x in sc):5.1f}%")
L.append(f"coverage (any correct candidate in the whole pool): original {sum(cov(base, t) for t in tasks)}, "
         f"SCoT {sum(cov(scot, t) for t in tasks)}, SCoT-only {sum(cov(scot, t) and not cov(base, t) for t in tasks)} "
         f"{[t for t in tasks if cov(scot, t) and not cov(base, t)]}")
L.append(f"{'rule':16s} {'mean':>7s} {'vs v21':>7s} {'task-se':>7s} {'+/- draws':>10s}")
for r in RULES:
    d = [x - y for x, y in zip(res[r], res["v21"])]
    gain = [(per[r][t] - per["v21"][t]) / 300 for t in tasks]
    L.append(f"{r:16s} {statistics.mean(res[r]):7.2f} {statistics.mean(d):+7.2f} "
             f"{statistics.pstdev(gain) * len(gain) ** .5:7.2f} {sum(x > 0 for x in d):4d}/{sum(x < 0 for x in d):<4d}")
    moved = sorted(((per[r][t] - per["v21"][t]) / 300, t) for t in tasks if per[r][t] != per["v21"][t])
    if r != "v21" and moved:
        L.append("    tasks: " + ", ".join(f"{t} {g:+.2f}" for g, t in moved if abs(g) >= 0.1))
print("\n".join(L)); (OUT / f"sel32_{R}_low{args.low}.log").write_text("\n".join(L) + "\n")
