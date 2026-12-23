"""Test tasks that kept their original wording (the course did not find it necessary to make them exact): where do the form rules, the wording fixes or the search step give another
answer than the plain weighted vote of all samples? CPU only. Written with Claude."""
import csv, json
from collections import Counter
import style79 as S, try73 as T
csv.field_size_limit(10**9); P = json.load(open("../v77/pool_test.json")); F = {r["task_id"]: r["outputs"] for r in csv.DictReader(open("../submission-v80.csv"))}; EXTRA = {"MBPP/" + x for x in open("../v83/ids2.txt").read().split()}
def KK(k):
    try: return T.K(json.loads(k))
    except OverflowError: return k
kept = [t for t in F if S.original(S.D(S.test[t])) > 0 and t not in EXTRA]; print(len(kept), "tasks with the original wording,", len(F) - len(kept), "reworded")
def plain(e, w): # no rule: every sample that ran counts
    c = Counter()
    for s, x in w.items():
        for k, *_ in e[s]:
            if k and not T.none(k): c[KK(k)] += x
    return c
for name, W in (("7B 1, Qwen3-8B 10, Qwen3.5-9B 10", dict(c7=1, q3=10, q35=10)), ("7B 1, Qwen3-8B 10 (Qwen3.5-9B not counted)", dict(c7=1, q3=10))):
    L = []
    for t in kept:
        c = plain(P[t], W); v = c.most_common(1)[0]
        if v[0] != KK(F[t]): L.append((t, v, c[KK(F[t])], sum(c.values())))
    print(f"\n== {name}: V80 differs from the plain vote on {len(L)} kept tasks")
    for t, v, f, n in L:
        sh = lambda k: "/".join(str(sum(bool(x[0]) and KK(x[0]) == k for x in P[t][s])) for s in ("c7", "q3raw", "q3", "q35")); veto = sum(bool(x[1]) for s in ("c7", "q3", "q35") for x in P[t][s] if x[0] and KK(x[0]) == v[0])
        print(f"  {t[5:]} {S.test[t]['entry_point']} | {' '.join(S.D(S.test[t]).split())[17:190]}\n      V80   {F[t][:130]} [{f}/{n}; 7B/Q3 first/Q3 repaired/Q3.5: {sh(KK(F[t]))}]\n      plain {v[0][:130]} [{v[1]}/{n}; {sh(v[0])}] broken rules on {veto} samples")
