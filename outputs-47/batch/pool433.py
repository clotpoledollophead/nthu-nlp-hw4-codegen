"""Open tasks (the forms with solved tasks in front prefer another result than the present answer): is the right result the winner of a pool of the three models (7B forms E426, quick chat programs after solved tasks E424, reasoning programs without solved tasks)? Labelled and practice tasks only.
Generative AI usage: written with help from Claude."""
import json, os, sys
HU = os.path.dirname(os.path.abspath(__file__)); OU = os.path.dirname(HU); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{OU}/v89nb")
from score89 import BE, V
LABU = json.load(open(f"{OU}/v89nb/cache/lab89.json")); KEEPU = set(json.load(open(f"{OU}/e308/kept308_form.json"))) - {f"MBPP/{x}" for x in "143 159 452 857 838".split()}; KU = lambda v: V.K(json.loads(v) if isinstance(v, str) else v)
F = [json.load(open(f"{OU}/e426/shares_{f}.json")) for f in ("header", "page", "middle")]; Q = {m: json.load(open(f"{OU}/e424/shares_quick_{m}.json")) for m in ("7b", "q35", "q3")}
def mean(L, w=None):
    M = {}; w = w or [1 / len(L)] * len(L)
    for s, x in zip(L, w):
        for r, y in s.items(): M[r] = M.get(r, 0) + x * y
    return M
for m in ("orig", "short2"):
    C = {}; rows = []
    for t in sorted((t for t in LABU[m] if m == "orig" or t in KEEPU), key=lambda t: int(t[5:])):
        a, ref = LABU[m][t]["answer"], KU(LABU[m][t]["ref"]); now = KU(a) if a else None; i = f"{m}|{t}"; W = mean([s.get(i, {}) for s in F])
        if not W: continue
        pools = {"7B": W, "three models": mean([mean([W, Q["7b"].get(i, {})]), Q["q35"].get(i, {}), Q["q3"].get(i, {})])}; open_ = max(W, key=W.get) != now
        rank = sorted(pools["three models"], key=pools["three models"].get, reverse=True); place = rank.index(ref) + 1 if ref in rank else 0
        top = rank[0]; C.setdefault(("open" if open_ else "agreed", "present right" if now == ref else "present wrong"), []).append((t[5:], "pool right" if top == ref else "pool = present" if top == now else "pool other", place))
    for k, v in sorted(C.items()): print(m, *k, len(v), {x: sum(r[1] == x for r in v) for x in ("pool right", "pool = present", "pool other")}, "| place of the right result in the pool:", sorted(r[2] for r in v) if k[1] == "present wrong" else "")
