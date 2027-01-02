"""V66 study: Qwen3.5-9B votes only where the answer is a plain number or true/false, in the slot of the 1.5B.
Models: 7B (40 samples, 1 vote each), Qwen3-8B (4 repaired, 10 each), Qwen3.5-9B (4 unrepaired step-4 samples, 10 each).
A task counts as number/true-false when the 7B + Qwen3-8B winner has only int/float/bool values. V61's rules unchanged.
  python v66.py test                              # what changes against submission-v61.csv (no answers exist: read by description)
  HW4_VAL=../val63/rewrites.json python v66.py val  # E198: 128 tasks with reference outputs
Setting fixed on 12-22 before the validation run: weight 10, unrepaired samples."""
# Generative AI usage: written with help from Claude (Anthropic).
import csv, json, sys
from collections import Counter
from pathlib import Path
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
import common47 as C
import rules45 as _r45, rules58 as _r58, spec_check as _sc
g, VAL = C.g, sys.argv[1] == "val"
assert VAL == bool(C.VAL_MODE)
D = Path("../val63" if VAL else "../v61"); R58 = ("main", "b", "c", "d"); DEV = {r["task_id"] for r in C.DEV}


def load(p, field="samples", idf="task_id"):
    out = {}
    for x in map(json.loads, open(p)):
        out.setdefault(x[idf], []).extend(x[field])
    return out


S1, SA, SB = (load(D / f) for f in ("s1.jsonl", "s2_2026.jsonl", "s2_2027.jsonl"))
Q4 = load(D / "q4_out.jsonl", "texts", "id")
Q5 = {x["id"]: x["texts"][0] for x in map(json.loads, open(D / "q5_out.jsonl"))}
Q35 = {k[2:] if VAL else k: v for k, v in load("../p65/q35.jsonl" if VAL else "../v65/q4_out.jsonl", "texts", "id").items()
       if not VAL or k.startswith("V|")}
desc = lambda r: r["prompt"].split("\n\nImplement")[0]
key = lambda o: json.dumps(o, sort_keys=True)
plain = lambda o: bool(o) and all(isinstance(v, (int, float, bool)) for v in o)


def bad(r, o):
    d, i = desc(r), r["inputs"]
    return bool(o) and bool(_r58.violations(d, i, o, R58) or _r45.violations(d, i, o)
                            or (r["task_id"] not in DEV and _sc.violations(d, i, o)))


def canon(v):  # equal numbers count as equal (template's scoring note)
    if isinstance(v, bool): return v
    if isinstance(v, (int, float)): return float(f"{v:.9g}")
    if isinstance(v, list): return [canon(x) for x in v]
    if isinstance(v, dict): return {k: canon(x) for k, x in v.items()}
    return v


same = lambda a, b: key(canon(a)) == key(canon(b))
POOL = {}
for r in C.TASKS:
    t = r["task_id"]
    if not r["inputs"] or (not VAL and t in DEV): continue
    codes = [(n, g["clean_code"](x, r)) for n, S in (("c7", SA), ("c7", SB), ("s1", S1)) for x in S[t]]
    for j, x in enumerate(Q4.get(t, [])):
        ok, c = C.has_program(Q5[f"{t}|{j}"], r) if f"{t}|{j}" in Q5 else (False, "")
        codes.append(("q3", c if ok else g["clean_code"](x, r)))
    codes += [("q35", g["clean_code"](x, r)) for x in Q35.get(t, [])]
    u = list(dict.fromkeys(c for _, c in codes))
    res = dict(zip(u, g["sandbox_pool"].map(lambda c: g["collect_outputs"](r, c) if c else [], u)))
    outs = [(n, _r58.normalize(desc(r), res[c]) if res[c] else res[c]) for n, c in codes]
    fl = [bad(r, o) for _, o in outs]
    POOL[t] = [[n, o, b] for (n, o), b in zip(outs, fl) if o]
Path("../v66/pool_%s.json" % sys.argv[1]).write_text(json.dumps(POOL))


def vote(p, w, plain_only=()):
    p = [x for x in p if w.get(x[0]) and (x[0] not in plain_only or plain(x[1]))]
    if any(not b for *_, b in p): p = [x for x in p if not x[2]]
    c, first = Counter(), {}
    for i, (n, o, _) in enumerate(p):
        k = key(o); c[k] += w[n]; first.setdefault(k, (i, o))
    if not c: return []
    keep = [k for k in c if any(v is not None for v in json.loads(k))] or list(c)
    return first[max(keep, key=lambda k: (c[k], -first[k][0]))][1]


def v66(p, w=10):
    b = vote(p, dict(c7=1, q3=10))
    return vote(p, dict(c7=1, q3=10, q35=w), ("q35",)) if plain(b) else b


CFG = {"V61 vote": lambda p: vote(p, dict(c7=1, s1=1, q3=10)), "V61 without 1.5B": lambda p: vote(p, dict(c7=1, q3=10)),
       "V66 (number/bool, x10)": v66, "V66 with x20": lambda p: v66(p, 20),
       "Qwen3.5 on every task x10": lambda p: vote(p, dict(c7=1, q3=10, q35=10)),
       "Qwen3.5 replaces Qwen3": lambda p: vote(p, dict(c7=1, s1=1, q35=10))}
A = {n: {t: f(p) for t, p in POOL.items()} for n, f in CFG.items()}
R = {r["task_id"]: r for r in C.TASKS}
if VAL:
    ref = {t: g["collect_outputs"](R[t], R[t]["code"]) for t in POOL}
    ref = {t: o for t, o in ref.items() if o and any(v is not None for v in o)}
    ok = {n: {t for t in ref if key(a[t]) == key(ref[t])} for n, a in A.items()}
    print(f"validation tasks {len(ref)}, number/true-false {sum(plain(o) for o in ref.values())}, with Qwen3.5 {sum(t in Q35 for t in ref)}")
    for n in CFG:
        w, l = ok[n] - ok["V61 vote"], ok["V61 vote"] - ok[n]
        print(f"{n}: right {len(ok[n])}  gained {sorted(w)}  lost {sorted(l)}")
else:
    sub = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open("../submission-v61.csv"))}
    print(f"test tasks {len(POOL)}, V61 answer number/true-false: {sum(plain(sub[t]) for t in POOL)}")
    for n in CFG:
        ch = [t for t in POOL if not same(A[n][t], sub[t])]
        print(f"{n}: differs from V61's CSV on {len(ch)}: {[t[5:] for t in ch]}")
    for t in [t for t in POOL if not same(A["V66 (number/bool, x10)"][t], sub[t])]:
        print(f"## {t} {desc(R[t])[:200]}\n   calls {str(R[t]['inputs'])[:200]}\n   V61 {key(sub[t])[:200]}\n   V66 {key(A['V66 (number/bool, x10)'][t])[:200]}")
