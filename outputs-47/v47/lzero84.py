"""E209, extra rule (fixed 12-23 12:26, before these answers existed): 103 train tasks, original wording, no examples, new samples. When at least 7 of the 8 reasoning samples
agree on something else than the 7B's majority, the reasoning models must be right at least 5 times and 3 times as often as the 7B. Also: how much does V77's vote change
with new reasoning samples? Usage: lzero84.py (after exdesc83.py eval). Written with Claude."""
import json
from collections import Counter
import try73 as T
J = lambda p: json.load(open(p)); a7, a3, a35, REF, V = J("../e209/a7.json"), J("../e209/a3.json"), J("../e209/a35.json"), J("../e209/ref.json"), J("../v77/pool_val.json")
def KK(k):
    try: return T.K(json.loads(k))
    except OverflowError: return k
R = {t: KK(v if isinstance(v, str) else json.dumps(v)) for t, v in REF.items()}; ids = [i[3:] for i in a3 if i.startswith("L0|") and i in a35 and i[3:] in R]
def maj(ks):
    c = Counter(KK(k) for k in ks if k); return c.most_common(1)[0] if c else (None, 0)
print(len(ids), "labelled train tasks with new reasoning samples"); [print(f"  {n}: majority right {sum(maj(a['L0|' + t])[0] == R[t] for t in ids)}") for n, a in (("7B", a7), ("Qwen3-8B", a3), ("Qwen3.5-9B", a35))]
for lo in (8, 7, 6, 5):
    c = Counter(); L = []
    for t in ids:
        x, m = maj(a3["L0|" + t] + a35["L0|" + t]); y, k = maj(a7["L0|" + t])
        if x and y and x != y and m >= lo: w = "reasoning" if x == R[t] else "7B" if y == R[t] else "neither"; c[w] += 1; L.append(f"{t[5:]}:{w} {m}/8 against {k}/{len(a7['L0|' + t])}")
    print(f"at least {lo} of 8 agree against the 7B's majority: {dict(c)}", "" if lo not in (7, 5) else " | ".join(L))
    if lo == 7: print("   EXTRA RULE", "PASSED" if c["reasoning"] >= 5 and c["reasoning"] >= 3 * c["7B"] else "not passed")
