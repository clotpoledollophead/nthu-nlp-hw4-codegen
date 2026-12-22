"""V78 experiment, last step: do votes of the plain-text samples (raw77.py) improve V76's vote on the validation tasks?
They are added to the V76 vote with weight w each, on every task / only where the answers are numbers or booleans / only where
the three chat sources do not all agree.   python plain78.py ../v78/pool_val.json"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, sys
from try73 import K, base76, plain, score, winner

P = json.load(open(sys.argv[1])); R = ["raw-7b", "raw-qwen3", "raw-qwen3.5"]
ok0, ids = score(P, base76); print(f"V76's vote: {len(ok0)}/{len(ids)}")
maj = lambda e, n: winner([(k if not b else "", 1) for k, b, _ in e.get(n, [])])[0]


def add(src, w, where):
    def f(e):
        w0, c = base76(e)
        if w0 is None: return w0, c
        if where == "numbers" and not plain(w0): return w0, c
        if where == "disputed" and len({K(json.loads(x)) if x else None for x in (maj(e, n) for n in ("c7", "q3", "q35"))}) == 1: return w0, c
        return winner([(k, x) for k, x in c.items()] + [(k, w) for n in src for k, b, _ in e.get(n, []) if k and not b])
    return f


for src in ([R[0]], [R[1]], [R[2]], R[:2], R[1:], R):
    for where in ("all", "numbers", "disputed"):
        line = []
        for w in (0.25, 0.5, 1, 2, 4):
            ok, _ = score(P, add(src, w, where)); line.append(f"w={w}: {len(ok)} (+{len(ok - ok0)} -{len(ok0 - ok)})")
        print(f"{'+'.join(x[4:] for x in src):>20} {where:>9} | " + "  ".join(line))
