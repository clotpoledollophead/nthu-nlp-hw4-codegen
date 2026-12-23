"""E228: in which kinds of disagreement is the vote weak? The kind is read from two results only (same values in another order, other nesting, text against a number, ...), never from the
description. Compares the two results with the most votes of every disputed labelled task. Written with Claude."""
import sys; sys.path.insert(0, "../e222"); from learn222 import *
def kind(v):
    return "none" if v is None else "bool" if isinstance(v, bool) else "number" if isinstance(v, (int, float)) else "text" if isinstance(v, str) else "dict" if isinstance(v, dict) else "list"
def flat(v): return [y for x in v for y in flat(x)] if isinstance(v, list) else [json.dumps(v)]
def depth(v): return 1 + max(map(depth, v), default=0) if isinstance(v, list) else 0
def diff(a, b):
    """General names for how two results of one call differ."""
    if a == b: return set()
    ka, kb = kind(a), kind(b)
    if ka != kb: return {"none against value" if "none" in (ka, kb) else "bool against value" if "bool" in (ka, kb) else "one value against list" if "list" in (ka, kb) else "other type"}
    if ka == "number": return {"nearly equal number" if abs(a - b) <= 0.02 * max(abs(a), abs(b)) else "whole against fraction" if (a == int(a)) != (b == int(b)) else "other number"}
    if ka == "bool": return {"opposite bool"}
    if ka == "text": return {"text layout" if "".join(filter(str.isalnum, a.lower())) == "".join(filter(str.isalnum, b.lower())) else "other text"}
    if ka == "dict": return {"dict"}
    if sorted(flat(a)) == sorted(flat(b)): return {"nesting" if depth(a) != depth(b) or len(a) != len(b) else "order"}
    if set(flat(a)) == set(flat(b)): return {"repeated items"}
    if depth(a) != depth(b): return {"nesting and values"}
    if not a or not b: return {"empty list against items"}
    if set(flat(a)) < set(flat(b)) or set(flat(b)) < set(flat(a)): return {"more or fewer items"}
    return {"other list"}
def tags(o1, o2):
    c = Counter(x for a, b in zip(o1, o2) for x in diff(a, b)); return c
if __name__ == "__main__":
    for w in SETS:
        S = {}; n = 0
        for t in E.M[w]:
            m = E.M[w][t]; c = Counter()
            for name, x in (("c7", 40 / max(len(m["c7"]), 1)), ("q3", 10), ("q35", 10)):
                for o in m[name]:
                    if o and not V.none(o): c[V.K(o)] += x
            if len(c) < 2: continue
            (k1, a), (k2, b) = c.most_common(2)
            if b < 6: continue
            n += 1; ans = V.K(V.answer(m)); main = tags(json.loads(k1), json.loads(k2)).most_common(1)[0][0]; s = S.setdefault(main, [0, 0, 0, []]); s[0] += 1; s[1] += ans == E.R[w][t]; s[2] += E.R[w][t] in (k1, k2)
            if ans != E.R[w][t]: s[3].append(t[5:])
        print(f"\n{w}: {n} tasks whose second result has at least 5% of the votes")
        for k, (n, r, p, bad) in sorted(S.items(), key=lambda x: -x[1][0]): print(f"  {k:26s} {n:3d} tasks, vote right {r:3d}, right one among the two {p:3d} | wrong: {' '.join(bad)}")
