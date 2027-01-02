"""E65: where does V21 lose points? Calibrates V21's vote agreement on the 131 labelled tasks, then applies it to
V21's 600 test tasks (outputs-v21/candidates-21.jsonl) to estimate where the test errors are.
  agreement = size of the winning output group / 18 candidates (Seed greedy, 7B greedy, 8 + 8 samples).
"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
ev = json.loads((ROOT / "outputs-26/ev26.json").read_text())
test = [json.loads(l) for l in open(ROOT / "data/test.jsonl")]
cand = {r["task_id"]: r for r in map(json.loads, open(ROOT / "outputs-v21/candidates-21.jsonl"))}
rows = {r["task_id"]: r for f in ("dev", "train") for r in map(json.loads, open(ROOT / f"data/{f}.jsonl"))}
RULES = [("string", r"\bstring|\bchar|\bword|substring|regex|vowel|letter|uppercase|lowercase|sentence|text\b"),
         ("collection", r"\blist|tuple|dictionar|\barray|element|\bsort|\bmatri|\bset\b|sublist"),
         ("math", r"number|\bsum\b|prime|digit|factorial|divisor|area|volume|perimeter|square|cube|integer|"
                  r"\bodd\b|\beven\b|power|binomial|series|triangle|circle|angle")]


def kind(prompt):
    s = prompt.lower().split("your code should")[0].split("implement this python function")[0]
    return next((k for k, p in RULES if re.search(p, s)), "other")


def vote(outs):
    cnt, first = Counter(o for o in outs if o is not None), {}
    for j, o in enumerate(outs):
        if o is not None:
            first.setdefault(o, j)
    if not cnt:
        return 0, 0
    w = max(cnt, key=lambda o: (cnt[o], -first[o]))
    return first[w], cnt[w]


BINS = [(18, 18, "18/18"), (15, 17, "15-17"), (12, 14, "12-14"), (9, 11, "9-11"), (5, 8, "5-8"), (0, 4, "0-4")]
binof = lambda v: next(b[2] for b in BINS if b[0] <= v <= b[1])

# 1) 131 labelled tasks: accuracy of V21's vote by agreement.
lab = defaultdict(lambda: [0, 0]); lab_type = defaultdict(lambda: [0, 0]); missed = []
for tid, e in ev.items():
    w, v = vote(e["out"]) if e["inputs"] else (0, 0)
    ok = e["ok"][w]
    lab[binof(v)][0] += ok; lab[binof(v)][1] += 1
    k = kind(rows[tid]["prompt"]); lab_type[k][0] += ok; lab_type[k][1] += 1
    if not ok:
        missed.append((tid, v, any(e["ok"]), k))
# 2) 600 test tasks: agreement distribution, expected errors.
tst = Counter(binof(r["votes"]) for r in cand.values())
tst_type = defaultdict(Counter)
for t in test:
    tst_type[kind(t["prompt"])][binof(cand[t["task_id"]]["votes"])] += 1
acc = {b: lab[b][0] / lab[b][1] if lab[b][1] else None for _, _, b in BINS}
no_exec = [t for t, r in cand.items() if not any(r["ok"])]

L = ["E65 V21 error analysis", "", "Vote agreement (winning group / 18) | 131 labelled: right/n | 600 test: n | expected test errors"]
tot_err = 0
for _, _, b in BINS:
    a = acc[b]; e = tst[b] * (1 - a) if a is not None else float("nan"); tot_err += 0 if a is None else e
    L.append(f"  {b:6s} | {lab[b][0]:3d}/{lab[b][1]:3d} ({(a or 0):.0%}) | {tst[b]:3d} | {e:5.1f}")
L.append(f"  expected test accuracy if the 131 calibration holds: {1 - tot_err / 600:.3f} (LB public 0.895)")
L.append("\nBy keyword type: 131 right/n | test agreement bins (" + " ".join(b for *_, b in BINS) + ")")
for k in ("string", "collection", "math", "other"):
    L.append(f"  {k:10s} {lab_type[k][0]:3d}/{lab_type[k][1]:3d} | " + " ".join(f"{tst_type[k][b]:5d}" for *_, b in BINS)
             + f" | n={sum(tst_type[k].values())}")
L.append(f"\nTest tasks with no runnable candidate: {len(no_exec)} {no_exec}")
L.append(f"\n131 misses ({len(missed)}): task, agreement, a correct candidate existed, type")
for m in sorted(missed, key=lambda m: -m[1]):
    L.append(f"  {m[0]:10s} {m[1]:2d}/18  {'yes' if m[2] else 'no ':3s}  {m[3]}")
low = sorted((r["votes"], t) for t, r in cand.items() if r["votes"] <= 8)
L.append(f"\nTest tasks with agreement <= 8/18 ({len(low)}): " + " ".join(f"{t.split('/')[1]}({v})" for v, t in low))
print("\n".join(L)); (ROOT / "outputs-30/err30.log").write_text("\n".join(L) + "\n")
