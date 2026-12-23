"""E221: a second labelled set with real answers: the homework's train and dev tasks with their ORIGINAL short descriptions (about half of the 24 affected test tasks have such a description).
Base answers were saved earlier: train from E209 (7B 20 programs, Qwen3-8B 4 before self-repair, Qwen3.5-9B 4), dev from V85's run. Reference = results of the reference program. Written with Claude."""
import sys; sys.path.insert(0, "../e213"); from common213 import *
import schemes213 as V
from collections import Counter
J = lambda p: json.load(open(O / p)); un = lambda k: json.loads(k) if isinstance(k, str) and k else (k or []); a7, a3, a35 = J("e209/a7.json"), J("e209/a3.json"), J("e209/a35.json"); REFS = {t: un(v) for t, v in J("e209/ref.json").items()}; TRAIN = {r["task_id"] for r in g["TRAIN"]}; DEVI = {r["task_id"] for r in g["DEV"]}
def pool():
    P = {}
    for t in TRAIN:
        if t in REFS and f"L0|{t}" in a3 and f"L0|{t}" in a35 and f"L0|{t}" in a7:
            q3 = [un(x) for x in a3[f"L0|{t}"]]; P[t] = dict(c7=[un(x) for x in a7[f"L0|{t}"]], q3=q3, q3first=q3, q35=[un(x) for x in a35[f"L0|{t}"]])
    orig = J("e213/pool_orig.json")
    for t in DEVI:
        if t in REFS and t in orig: P[t] = orig[t]
    return P
if __name__ == "__main__":
    print("kinds:", {n: Counter(k.split("|")[0] for k in d) for n, d in (("a7", a7), ("a3", a3), ("a35", a35))}, "| reference results", len(REFS), "of them train", len(TRAIN & set(REFS)), "dev", len(DEVI & set(REFS)))
    P = pool(); R = {t: V.K(REFS[t]) for t in P}; import collections
    sys.path.insert(0, "../e214"); import prep214 as A
    def ans(m):  # the 7B has 20 programs here instead of 40: they count double
        m = dict(m); m["c7"] = m["c7"] * (2 if len(m["c7"]) == 20 else 1); return m
    P = {t: ans(m) for t, m in P.items()}; ok = {t for t in P if V.K(V.answer(P[t])) == R[t]}; dis = {t for t in P if len(A.options(P[t])) >= 2}; has = {t for t in P if any(o and V.K(o) == R[t] for n in P[t] for o in P[t][n])}
    print(f"{len(P)} tasks ({len(set(P) & TRAIN)} train, {len(set(P) & DEVI)} dev): vote right {len(ok)}; disputed {len(dis)}, vote right on {len(ok & dis)} of them; wrong although a right result exists {len(has - ok)}; wrong, never right {len(set(P) - has)}")
    maj = lambda L: (lambda c: c.most_common(1)[0][0] if c else None)(Counter(V.K(o) for o in L if o and not V.none(o)))
    for n in ("c7", "q3first", "q35"): print("  alone", n, sum(maj(P[t][n]) == R[t] for t in P))
    print("fixable:", " ".join(t[5:] for t in sorted(has - ok))); json.dump({t: m for t, m in P.items()}, open(Path(__file__).resolve().parent / "pool221.json", "w"))
