"""E219: what the small checker is worth in the vote. Every check works on result groups: score of a group = mean P(Yes) of up to 4 of its programs.
  c1 = drop the 7B's rejected groups, c2 = drop rejected first answers (and Qwen3.5-9B's), c3 = after self-repair keep the version with the higher score, c4 = after the vote switch to a group with a clearly higher score,
  w = the score as an extra vote (w x mean P(Yes)). Models: all three, or one of them left out. Right answers on the 128 labelled tasks (train tasks scored by a model that never saw them),
  V85's answers among the 24 affected test tasks, and changes on the other 576. Usage: eval219.py [zero|lora]. Written with Claude."""
import sys
sys.path.insert(0, "../e213"); import json, itertools; import schemes213 as V; from collections import Counter
from pathlib import Path
H = Path(__file__).resolve().parent; which = sys.argv[1] if len(sys.argv) > 1 else "lora"; d = json.load(open(H / "check219.json")); p = {int(i): v for i, v in json.load(open(H / ("p219_zero.json" if which == "zero" else "p219.json")))[which].items()}; KEY = V.K
S = {s: {t: {k: (lambda x: sum(x) / len(x) if x else 0.5)([p[i] for i in ids if i in p]) for k, ids in g.items()} for t, g in d["groups"][s].items()} for s in d["groups"]}
KNOWN = {"MBPP/" + t for t in "106 143 651 709 951 490 906 374 26 104 534 391 857 411 387 243 652 218 899 838 907 128 241 452".split()}; dev = {t for t in V.VAL if t not in d["fold"]}
pairs = [(p[i], x["label"]) for i, x in enumerate(d["items"]) if x["set"] == "L" and i in p]; pos = [a for a, y in pairs if y]; neg = [a for a, y in pairs if not y]; auc = sum((a > b) + 0.5 * (a == b) for a in pos for b in neg) / (len(pos) * len(neg))
multi = [t for t in V.VAL if len(S["L"][t]) > 1 and KEY(V.ref[t]) in S["L"][t]]; top = sum(max(S["L"][t], key=S["L"][t].get) == KEY(V.ref[t]) for t in multi)
print(f"{which}: AUC {auc:.3f} | accuracy at 0.5: right programs accepted {sum(a >= .5 for a in pos) / len(pos):.0%}, wrong ones rejected {sum(a < .5 for a in neg) / len(neg):.0%} | highest score = right result in {top} of {len(multi)} tasks with several results")
NONE, FORM = {}, {}
def pre(m):
    """Every result list as keys (None = nothing usable), computed once per task."""
    out = {}
    for n, L in m.items():
        ks = []
        for o in L:
            k = KEY(o) if o else None
            if k is not None and k not in NONE: NONE[k] = V.none(o); f = [V.struct(v) for v in o]; FORM[k] = None if None in f else json.dumps(f)
            ks.append(k)
        out[n] = ks
    return out
PRE = {"L": {t: pre(m) for t, m in V.VAL.items()}, "T": {t: pre(m) for t, m in V.TEST.items()}}; REFK = {t: KEY(v) for t, v in V.ref.items()}; V85K = {t: KEY(v) for t, v in V.V85.items()}; EMPTY = KEY([])
def vote(keys, wt):
    c, first = Counter(), {}
    for i, (k, x) in enumerate(zip(keys, wt)):
        if k is not None: c[k] += x; first.setdefault(k, i)
    return c, first
def answer(m, sc, leave=None, c1=0, c2=0, c3=False, c4=0, w=0):
    s = lambda k: sc.get(k, 0.0) if k is not None and not NONE[k] else 0.0; m = dict(m)
    if leave: m = {n: ([] if n == leave or (leave == "q3" and n == "q3first") else v) for n, v in m.items()}
    if c3 and m["q3"]: m["q3"] = [a if s(a) > s(b) else b for a, b in zip(m["q3first"], m["q3"])]
    keep = lambda L, t: [k if s(k) >= t else None for k in L] if any(k is not None and s(k) >= t for k in L) else L
    if c1: m["c7"] = keep(m["c7"], c1)
    if c2: m["q3"], m["q35"], m["q3first"] = keep(m["q3"], c2), keep(m["q35"], c2), keep(m["q3first"], c2)
    n_first = m["q3first"] + m["q35"]; gate_all = not m["q3"]; keys, wt = m["c7"] + m["q3"], [1] * len(m["c7"]) + [10] * len(m["q3"]); top = lambda c, first: max([k for k in c if not NONE[k]] or list(c), key=lambda k: (c[k], -first[k]))
    c, first = vote(keys, wt); form = FORM[top(c, first)] if c else None
    x = [k if k is not None and (gate_all or (form is not None and FORM[k] == form)) else None for k in m["q35"]]; c, first = vote(keys + x, wt + [10] * len(x))
    if not c: return EMPTY
    if w:
        for k in c: c[k] += 0 if NONE[k] else w * sc.get(k, 0)
    a = top(c, first); ag = Counter(k for k in n_first if k is not None and not NONE[k])
    if ag and len(n_first) >= 8 and ag.most_common(1)[0][1] >= 7: a = ag.most_common(1)[0][0]
    if c4:
        k = max(c, key=lambda k: s(k))
        if s(k) - s(a) >= c4 and c[k] >= 2: a = k
    return a
def run(**kw):
    lab = [t for t in V.VAL if answer(PRE["L"][t], S["L"][t], **kw) == REFK[t]]; bad = [t for t in V.TEST if answer(PRE["T"][t], S["T"].get(t, {}), **kw) != V85K[t]]
    return len(lab), sum(t in dev for t in lab), sum(t in KNOWN and t not in bad for t in V.TEST), [t[5:] for t in bad if t not in KNOWN]
if __name__ == "__main__":
    plain = {}; names = {None: "all three models", "c7": "without the 7B", "q3": "without Qwen3-8B", "q35": "without Qwen3.5-9B"}; best = {}
    for leave in names:
        base = run(leave=leave); plain[leave] = (base[0], base[2]); print(f"\n{names[leave]}, no checker: labelled {base[0]}/128 (dev {base[1]}/{len(dev)}), affected {base[2]}/24, other test answers changed {len(base[3])}")
        for label, grid in (("1 check the 7B's programs", [dict(c1=t) for t in (.1, .2, .3, .5)]), ("2 check the reasoners' answers", [dict(c2=t) for t in (.1, .2, .3, .5)]), ("3 check the self-repair", [dict(c3=True)]), ("4 check the vote", [dict(c4=t) for t in (.2, .3, .5, .7)]),
                            ("score as a vote", [dict(w=x) for x in (5, 10, 20, 40, 80)]), ("all four checks", [dict(c1=a, c2=b, c3=True, c4=e) for a in (.1, .3) for b in (.1, .3) for e in (.3, .5, .7)])):
            if (leave == "q3" and "c3" in grid[0] and len(grid[0]) == 1): continue
            res = [(run(leave=leave, **kw), kw) for kw in grid]; (l, dv, kn, ch), kw = max(res, key=lambda r: (r[0][0], -len(r[0][3]))); print(f"   {label:32s} best on labelled {l} (dev {dv}), affected {kn}, others changed {len(ch)} | {kw} | all settings: labelled {[r[0][0] for r in res]} affected {[r[0][2] for r in res]}")
            best[leave, label] = (l, kn, len(ch))
    # luck test: the same grids with the scores shuffled among the groups; a check counts only if fewer than 5% of the shuffled runs reach its result
    import random; GRIDS = {"1 check the 7B's programs": [dict(c1=t) for t in (.1, .2, .3, .5)], "2 check the reasoners' answers": [dict(c2=t) for t in (.1, .2, .3, .5)], "4 check the vote": [dict(c4=t) for t in (.2, .3, .5, .7)], "score as a vote": [dict(w=x) for x in (5, 10, 20, 40, 80)], "all four checks": [dict(c1=a, c2=b, c3=True, c4=e) for a in (.1, .3) for b in (.1, .3) for e in (.3, .5, .7)]}
    cand = [k for k, v in best.items() if k[1] in GRIDS and (v[0], v[1]) > plain[k[0]] and v[0] >= plain[k[0]][0] and v[1] >= plain[k[0]][1]]; print("\nbetter than the same models without the checker:", cand or "none"); real, rnd, N, luck = {s: {t: dict(x) for t, x in S[s].items()} for s in S}, random.Random(7), 40, {k: 0 for k in cand}
    for _ in range(N if cand else 0):
        for s in S:
            pool = [v for x in real[s].values() for v in x.values()]; rnd.shuffle(pool); it = iter(pool)
            for t in S[s]: S[s][t] = {k: next(it) for k in real[s][t]}
        for k in cand:
            res = [run(leave=k[0], **kw) for kw in GRIDS[k[1]]]; r = max(res, key=lambda r: (r[0], -len(r[3]))); luck[k] += (r[0], r[2]) >= (best[k][0], best[k][1])
    for k in cand: print(f"   {names[k[0]]}, {k[1]}: {luck[k]} of {N} shuffled runs are as good")
    ok = [k for k in cand if k[0] and best[k][0] >= 116 and best[k][1] >= 3 and luck[k] < 0.05 * N]; print("rule (one model replaced, labelled >= 116, affected >= 3, better than without the checker, not reached by luck):", ok or "nothing passes")
