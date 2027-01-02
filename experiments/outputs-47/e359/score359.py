"""E359, rule 1: does the vote of step 5 get better with eight more programs per reasoning model, and do they bring right results that no program gave before? No comparison is needed for this.
The total weight of every reasoning model stays 40 (40 / number of its programs each); Qwen3.5-9B only takes part if the leading answer consists of numbers or true/false values, as in step 5; the agreement rule becomes "at least 7/8 of all reasoning programs".
Truth: reading list (test, precise descriptions; compares whole versions only), references of the labelled tasks. Usage: score359.py Q3_FILES Q35_FILES [MODES, "test style"] (jsonl files separated by commas, ids MODE|TASK). Writes results359.json (counts per result) for the next step. Written with Claude."""
import json, os, sys
from collections import Counter, defaultdict
A = sys.argv[1:]; F3, F35 = ([os.path.abspath(x) for x in a.split(",")] for a in A[:2]); MODES = (A[2] if len(A) > 2 else "test style").split(); HERE = os.path.dirname(os.path.abspath(__file__)); os.environ["TAG"] = "_n92"; sys.argv = ["x"]; sys.path.insert(0, f"{HERE}/../v89nb")
from score89 import *
O_ = f"{HERE}/.."; sys.path[:0] = [f"{O_}/e213", f"{O_}/e221"]; cwd = os.getcwd(); os.chdir(f"{O_}/e244"); from common213 import *; os.chdir(cwd)
OLD = {m: json.load(open(f"{O_}/e340/programs_{m}.json")) for m in MODES}; own = json.load(open(f"{O_}/v89nb/own89.json")); ROWS = {}
def row(m, t): return ROW[t] if m == "test" else dict(ROW[t], prompt=L[m][t]["prompt"])
def run(it):
    m, t, x = it
    try: c = g["clean_code"](x, row(m, t)); o = g["collect_outputs"](row(m, t), c) if c else []; return V.K(o) if o and not V.none(o) else None
    except Exception: return None
NEW = {s: defaultdict(Counter) for s in ("q3", "q35")}; SIZE = {s: Counter() for s in NEW}; BY = {}
for s, f in (("q3", F3), ("q35", F35)):
    for part in f:
        items = [(*r["id"].split("|"), x) for r in map(json.loads, open(part)) for x in r["texts"] if r["id"].split("|")[0] in MODES] if os.path.exists(part) else []
        for (m, t, _), o in zip(items, g["sandbox_pool"].map(run, items)): SIZE[s][m, t] += 1; NEW[s][m, t][o] += 1; BY.setdefault((s, os.path.basename(part)), []).append((m, t, o))
json.dump({s: {f"{m}|{t}": {k or "": n for k, n in c.items()} for (m, t), c in D.items()} for s, D in NEW.items()}, open(f"{HERE}/results359.json", "w"))
def structure(v): return "number" if isinstance(v, (bool, int, float)) else (None if None in (p := [structure(x) for x in v]) else p) if isinstance(v, list) else None
def count(m, t, s): return Counter({V.K(json.loads(k)): sum(b[s].values()) for k, b in OLD[m][t]["results"].items() if s in b})
def step5(m, t, more):
    c7, q3, first, q35 = (count(m, t, s) for s in ("c7", "q3", "q3first", "q35")); n3 = n35 = 4
    if more: a, b = NEW["q3"][m, t], NEW["q35"][m, t]; n3 += SIZE["q3"][m, t]; n35 += SIZE["q35"][m, t]; q3, first, q35 = (x + Counter({k: v for k, v in y.items() if k}) for x, y in ((q3, a), (first, a), (q35, b)))
    S = Counter(c7)
    for k, v in q3.items(): S[k] += v * 40 / n3
    if not S: return None
    lead = max(S, key=lambda k: (S[k], k)); form = [structure(x) for x in json.loads(lead)]
    if None not in form:
        for k, v in q35.items():
            if [structure(x) for x in json.loads(k)] == form: S[k] += v * 40 / n35
    win = max(S, key=lambda k: (S[k], k)); every = first + q35
    if every and (top := every.most_common(1)[0])[1] >= 7 / 8 * (n3 + n35): win = top[0]
    return win
for m in MODES:
    good = (lambda t, r: r in OK[t]) if m == "test" else (lambda t, r, R={t: V.K(x["ref"]) for t, x in L[m].items()}: r == R[t]); T = [t for t in (READ if m == "test" else L[m]) if t in OLD[m]]
    a, b = ({t: step5(m, t, more) for t in T} for more in (False, True)); x, y = ({t for t in T if s[t] and good(t, s[t])} for s in (a, b)); asked = [t for t in T if SIZE["q3"][m, t] or SIZE["q35"][m, t]]
    print(f"{m}: {len(T)} tasks, {len(asked)} with new programs ({sum(SIZE['q3'][m, t] for t in T)} + {sum(SIZE['q35'][m, t] for t in T)}) | vote right {len(x)} -> {len(y)} (+ {short(y - x)} | - {short(x - y)})")
    had = lambda t: {V.K(json.loads(k)) for k in OLD[m][t]["results"]}; fresh = {t: [k for s in NEW for k in NEW[s][m, t] if k and k not in had(t)] for t in asked}
    print(f"   results that no program gave before: {sum(len(set(v)) for v in fresh.values())} in {sum(bool(v) for v in fresh.values())} tasks; right ones: {short(t for t in asked if any(good(t, k) for k in fresh[t]))}")
    for s in NEW: r = [(sum(v for k, v in count(m, t, s if s == "q35" else "q3first").items() if good(t, k)) / 4, sum(v for k, v in NEW[s][m, t].items() if k and good(t, k)) / SIZE[s][m, t]) for t in asked if SIZE[s][m, t]]; print(f"   {s}: share of right programs before {mean([p for p, _ in r]) or 0:.3f}, new ones {mean([q for _, q in r]) or 0:.3f}")
for (s, part), v in BY.items():
    for m in MODES:
        x = [(o is not None and (o in OK[t] if m == "test" else o == V.K(L[m][t]["ref"])), t) for q, t, o in v if q == m and (m != "test" or t in READ)]
        if x: print(f"   {part}: {m} {len(x)} programs, right {sum(r for r, _ in x) / len(x):.3f}, tasks with a right one {len({t for r, t in x if r})} of {len({t for _, t in x})}")
if "test" in MODES:
    ch = {t: (step5("test", t, False), step5("test", t, True)) for t in OLD["test"] if SIZE["q3"]["test", t] or SIZE["q35"]["test", t]}; ch = {t for t, (p, q) in ch.items() if p != q}; print("test: the vote changes for", len(ch), "tasks:", short(ch), "| of the 24 affected:", short(ch & set(KN)))
