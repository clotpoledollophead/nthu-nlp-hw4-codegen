"""E466 preparation: the changes that the 7B (P) and the quick comparison (J) support and only the slower look (T) blocks.  Known tasks first, then the test.  Usage: noT466.py.  Generative AI usage: written with help from Claude."""
import contextlib, csv, io, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
with contextlib.redirect_stdout(io.StringIO()): import reach466 as R
E = R.E; s_ = R.s_; r2 = R.r2; pos = lambda x: x is not None and x > 0
def text(m, t):
    if m == "orig": return next(json.loads(l)["prompt"] for f in ("train", "dev") for l in open(f"{R.O}/../data/{f}.jsonl") if json.loads(l)["task_id"] == t).partition("\n")[0]
    return R.T[t]["prompt"].partition("\n")[0] if t in R.T else "?"
for m in ("orig", "short2"):
    for (mm, t, new), f in sorted(R.seen.items(), key=lambda x: x[0][:2]):
        if mm != m or not (pos(f["P"]) and pos(f["J"])) or pos(f["T"]): continue
        c = f["c"]; old, nw, ref = json.loads(c["old"]), json.loads(new), E.V.K(E.L[m][t]["ref"]); ref = json.loads(ref) if isinstance(ref, str) else ref
        i = next((i for i in range(len(old)) if json.dumps(nw[i]) != json.dumps(old[i])), 0)
        print(f"{m:6} {t[5:]:4} {E.outcome(m, t, c):7} P {r2(f['P'])} M {r2(f['M'])} J {r2(f['J'])} T {r2(f['T'])} | old {s_(old[i], 40)} | new {s_(nw[i], 40)} | right {s_(ref[i] if isinstance(ref, list) else ref, 40)} | {text(m, t)[:120]}")
