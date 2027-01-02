"""Idea S, part 8: originally worded test tasks where >= 3 of the 6 panel sets (majority of each) agree on an answer that is not V77's.
Also: tasks where V77's answer appears in less than 10% of all panel samples. Written with Claude."""
import csv, json, sys
from collections import Counter
import try73 as T, style79 as S
exec("_c = T.canon" + open("panel79f.py").read().split("_c = T.canon")[1].split("V = json")[0]); csv.field_size_limit(10**9)
P = json.load(open("../v78/panel_test.json")); F = {r["task_id"]: r["outputs"] for r in csv.DictReader(open("../submission-v77.csv"))}; K = lambda x: T.K(json.loads(x))
O = json.load(open("../v78/original79.json")); O = set(O if isinstance(O, list) else O.keys()); O = {t if t.startswith("MBPP") else f"MBPP/{t}" for t in O}
seen = {f"MBPP/{x}" for x in "867 60 411 128 857 301 185 143 513 819 916 275 26 124 211 462 386 104 106 20 475 255 125 198 72 529 244 15 138 838 454 570 417 76 652 375 209 490 391 914 906 899 613 473 452 340 114 229 371 387 243 614 856 346 509 761".split()}
print("original wording:", len(O)); n = 0
for t, e in P.items():
    if t not in F: continue
    v = K(F[t]); mj = {}
    for m, x in e.items():
        x = [K(k) for k in x if k]
        if x: mj[m] = Counter(x).most_common(1)[0][0]
    alt = Counter(a for a in mj.values() if a != v).most_common(1); al = [K(k) for x in e.values() for k in x if k]; sh = sum(k == v for k in al) / max(1, len(al))
    if t in seen: continue
    if (alt and alt[0][1] >= 3) or sh < 0.10:
        n += 1; print(f"{t} orig={t in O} | {alt[0][1] if alt else 0} of {len(mj)} sets agree on another answer | V77's share of all panel samples {sh:.2f}\n   {S.D(S.test[t])[:230]}\n   in    {json.dumps(S.test[t].get('test_input', ''))[:200]}\n   V77   {v[:200]}\n   panel {alt[0][0][:200] if alt else ''}")
print(n, "tasks")
