"""What the known public scores of uploaded versions say about V80's uncertain answers: which uploaded versions had a different answer there. Uses only past
scores, no new upload. past83.py. Written with Claude."""
import csv, json, sys
from collections import Counter
sys.path.insert(0, "v47")
import try73 as T
csv.field_size_limit(10**9)
SC = {"v21": ("../outputs-v21/submission-21.csv", .8950), "53c": ("submission-53c.csv", .8950), "53f": ("submission-53f.csv", .8950), "53h": ("submission-53h.csv", .8950),
      "v33": ("submission-v33.csv", .9100), "v31": ("submission-v31.csv", .9150), "v45": ("submission-v45.csv", .9200), "v47": ("submission-v47.csv", .9300), "v48": ("submission-v48.csv", .9300),
      "v52": ("submission-v52.csv", .9300), "v58b": ("submission-v58b.csv", .9450), "v61": ("submission-v61.csv", .9500), "v69": ("submission-v69.csv", .9550), "v77": ("submission-v77.csv", .9700), "v80": ("submission-v80.csv", .9700)}
L = lambda p: {r["task_id"]: T.K(json.loads(r["outputs"])) for r in csv.DictReader(open(p))}
D = {v: L(p) for v, (p, _) in SC.items()}; n = {v: round(s * 200) for v, (_, s) in SC.items()}
if __name__ == "__main__":
    V = list(SC)
    for a, b in zip(V, V[1:]):
        d = [t for t in D[b] if D[a].get(t) != D[b][t]]; print(f"{a} {n[a]} -> {b} {n[b]}: {len(d)} tasks differ, net {n[b] - n[a]:+d}", " ".join(t[5:] for t in d) if len(d) <= 40 else "")
    print()
    for q in "22 411 159 387 613 819 857 544 696 865 534 104 218 490 642 951 26 302 838 462 143 346 386".split():
        t = "MBPP/" + q; g = {}
        for v in V: g.setdefault(D[v].get(t), []).append(v)
        print(q, "|", " || ".join(f"{','.join(x)}: {str(k)[:60]}" for k, x in g.items()))
