"""E264, second way of using the same answers: every task as a small tournament. l(i, j) = log-odds that result i is right rather than j: for V87's result against a challenger the summed evidence (scores file, s = tanh(S / 2)), for two
challengers the thinking comparison (letters written, mean m, log((1 + m) / (1 - m)) with p limited to 0.02-0.98). Rating of a result = mean of its l against all results of the tournament (itself = 0), the least-squares solution of a
complete paired comparison; the best rating wins and replaces V87's result if it is at least LIMIT ahead of it. A pair of challengers that was not asked counts with the difference of their scores against V87. No weights, no labels.
Usage: rate264.py F_test,F_lab b_q35.jsonl OUT_PREFIX. Written with Claude."""
import os, re, sys; ARGR4 = [",".join(os.path.abspath(p) for p in a.split(",")) for a in sys.argv[1:]]; sys.argv = [sys.argv[0], "none", "none"]; HR4 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HR4); from chal264b import *
import math
S, D, T = score_files(ARGR4[0]), load(), {}
for r in map(json.loads, open(ARGR4[1])):
    k, o = r["id"].rsplit("|", 1)
    for x in r["texts"]:
        l = re.findall(r"(?i)answer\W{0,6}(?:result\W{0,3})?([AB])\b", x)
        if l: T.setdefault(k, []).append((1 if l[-1].upper() == "B" else -1) * (1 if o == "vo" else -1))  # > 0: the second one is better
def lo(m): p = min(.98, max(.02, (1 + m) / 2)); return math.log(p / (1 - p))
L4 = {k: 2 * math.atanh(max(-.9999, min(.9999, s))) for k, s in S.items()}; G5 = defaultdict(list); [G5["|".join(k.split("|")[:2])].append(k) for k in S]; out, moved = {}, []
for wt, ks in G5.items():
    top = sorted(ks, key=lambda k: -L4[k])[:3]; asked = {tuple(D[k]["pair"]): sum(v) / len(v) for k, v in T.items() if k.startswith(wt + "|")}
    if not asked: out.update({k: L4[k] for k in ks}); continue
    def l(i, j): return lo(-asked[i, j]) if (i, j) in asked else lo(asked[j, i]) if (j, i) in asked else L4[i] - L4[j]
    n = len(top) + 1; rate = {i: (L4[i] + sum(l(i, j) for j in top if j != i)) / n for i in top}; old = sum(-L4[i] for i in top) / n
    for k in ks: out[k] = rate[k] - old if k in rate else -9.0
    a, b = max(top, key=lambda k: L4[k]), max(top, key=lambda k: rate[k])
    if a != b: moved.append(f"{wt.split('/')[1] if '/' in wt else wt}:{a.split('|')[2]}->{b.split('|')[2]}")
for part in ("test", "lab"): open(f"{ARGR4[2]}_{part}.jsonl", "w").write("".join(json.dumps({"id": f"{k}|vo", "p": [{"a": (1 + s) / 2, "b": (1 - s) / 2, "both": 0, "neither": 0}]}) + "\n" for k, v in out.items() if (k.split("|")[0] == "test") == (part == "test") for s in [math.tanh(v / 2)]))
print(len(T), "pairs of challengers answered; another challenger on top in:", " ".join(moved) or "-")
