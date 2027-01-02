"""Same content, another form: when most of Coder-7B's new completions return another KIND of value (1/0 instead of true/false, text instead of a list, ...) than the answer in place, which kind is right? Labelled tasks (own sentences), practice set, and the test tasks concerned. Written with help from Claude."""
import csv, json, math, os, re, sys
HT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{HT}/v89nb"); csv.field_size_limit(10**9)
from score89 import BE, V, signal, total
KT = lambda v: V.K(json.loads(v) if isinstance(v, str) else v); LT = json.load(open(f"{HT}/v89nb/cache/lab89.json")); OT = json.load(open(f"{HT}/v89nb/own89.json")); ST = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(f"{HT}/submission-v101.csv"))}
KEEPT = set(json.load(open(f"{HT}/e308/kept308_form.json"))) - {f"MBPP/{x}" for x in "143 159 452 857 838 411 490".split()}
FT = [f"e426/shares_{x}" for x in ("header", "page", "middle")] + [f"e430/shares_{x}" for x in ("rand_header", "rand_page", "rand_middle", "quirk", "hundred")]; SS = [json.load(open(f"{HT}/{f}.json")) for f in FT]
CT = {m: json.load(open(f"{HT}/v89nb/cache/comp_{m}_n1.json")) for m in ("orig", "short2")}
def kind(v, depth=0):
    if isinstance(v, bool): return "bool"
    if v is None: return "none"
    if isinstance(v, (int, float)): return "num"
    if isinstance(v, str): return "text"
    if isinstance(v, dict): return "dict"
    if isinstance(v, list): return "list" if depth else "list(" + "/".join(sorted({kind(x, 1) for x in v})) + ")"
    return "?"
sig = lambda o: "|".join(sorted({kind(x) for x in o} - {"list()"})) if isinstance(o, list) else "?"
def v101(m):
    A = {t: x["answer"] for t, x in LT[m].items()}; best = {}
    for k, c in CT[m].items():
        t = k.split("|")[0]; s = [v for v in (signal(c, x) for x in "JPT") if v is not None]
        if signal(c, "J") is None or min(s) <= 0: continue
        e = total(c, "JPTG")
        if e >= math.log(3) and e > best.get(t, (0,))[0]: best[t] = (e, c["outputs"])
    return {**A, **{t: o for t, (_, o) in best.items()}}
for m in ("orig", "short2", "test"):
    A = v101(m) if m != "test" else {t: o for t, o in ST.items() if OT[t]}; T = [0, 0, 0, 0]; rows = []
    for t, a in A.items():
        if not a or m == "short2" and t not in KEEPT: continue
        M = {}; best = {}
        for s in SS:
            for r, x in s.get(f"{m}|{t}", {}).items():
                g = sig(json.loads(r) if isinstance(r, str) else r); M[g] = M.get(g, 0) + x / len(SS); best.setdefault(g, {}); best[g][r] = best[g].get(r, 0) + x / len(SS)
        if not M: continue
        top = max(M, key=M.get); mine = sig(json.loads(json.dumps(a)))
        if top == mine or M[top] < 0.5: continue
        r = max(best[top], key=best[top].get); ref = LT[m][t]["ref"] if m != "test" else None
        w = "" if ref is None else "kind right" + (" and result right" if KT(r) == KT(ref) else "") if sig(json.loads(json.dumps(ref))) == top else "present kind right" + (", present answer right" if KT(a) == KT(ref) else "") if sig(json.loads(json.dumps(ref))) == mine else "both kinds wrong"
        rows.append((M[top], M.get(mine, 0), t[5:] + ("r" if m == "orig" and t in BE else ""), mine, top, w, json.dumps(a)[:70], str(r)[:70]))
    print(f"\n{m}: {len(rows)} tasks where at least half of the completions return another kind")
    for x in sorted(rows, reverse=True): print(f"   {x[2]:>5} completions {x[0]:.2f} for {x[4]}, {x[1]:.2f} for the present {x[3]} | {x[5]} | {x[6]} -> {x[7]}")
