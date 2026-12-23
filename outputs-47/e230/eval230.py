"""E230: other reasoning models as readers, on the 128 labelled tasks in both wordings (real answers): alone, in the place of each of the three models (V87's hand-set vote), and every trio of
7B + two readers in the learned vote. Rule (written before any result): a trio must reach >= 223 of 256 with >= 108 on the original descriptions, or, with V87's vote, >= 223 with neither set lower
than now (104, 115); the best one that passes goes to the test tasks. Usage: eval230.py. Written with Claude."""
import os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("OMP_NUM_THREADS", "1"); sys.path.insert(0, "../e222")
from learn222 import *
from pathlib import Path
from itertools import combinations
from multiprocessing import get_context
H = Path(__file__).resolve().parent; O = H.parent; g = E.g; VALR = __import__("common216").VAL; ROWS = {"orig": E.ROW, "style": VALR}
FILES = {"twil": ("e225/twil_orig_out.jsonl", "e225/twil_style.json"), **{p.name[4:-11]: (f"e230/{p.name}", f"e230/{p.name.replace('_orig', '_style')}") for p in sorted(H.glob("out_*_orig.jsonl"))}}
def outputs(name, w):
    f = O / FILES[name][w == "style"]
    if not f.exists(): return None
    if f.suffix == ".json": return {t: [E.un(o) if isinstance(o, str) else o for o in L] for t, L in json.load(open(f)).items()}
    rows = [json.loads(l) for l in open(f)]; store = H / f"outs_{name}_{w}.json"
    if len(rows) < 128: return None
    if not store.exists(): json.dump({r["id"]: list(g["sandbox_pool"].map(lambda s: g["collect_outputs"](ROWS[w][r["id"]], g["clean_code"](s, ROWS[w][r["id"]])), r["texts"])) for r in rows}, open(store, "w"))
    cut = sum(sum(r["cut"]) for r in rows); n = sum(len(r["cut"]) for r in rows); print(f"  ({name}, {w}: reasoning cut {cut} of {n}, median length {sorted(x for r in rows for x in r.get('think_tokens', [0]))[n // 2]} tokens)"); return json.load(open(store))
maj = lambda L: (lambda c: c.most_common(1)[0][0] if c else None)(Counter(V.K(o) for o in L if o and not V.none(o)))
def right(w, f): return {t for t in E.M[w] if f(t) == E.R[w][t]}
def trio(names):
    """Learned vote with the shares of the 7B and of the given readers only."""
    T = {}
    for w in SETS:
        T[w] = {}
        for t in E.M[w]:
            S = [shares(E.M[w][t]["c7"], max(len(E.M[w][t]["c7"]), 1))] + [shares(D[n][w].get(t, []), 4) for n in names]; keys = sorted({k for s in S for k in s})
            if keys: T[w][t] = keys, np.array([[s.get(k, 0.0) for s in S] for k in keys])
    r = cv(T, 1.0); return names, {w: len(r[w]) for w in SETS}
if __name__ == "__main__":
    D = {n: {w: {t: E.M[w][t][n] for t in E.M[w]} for w in SETS} for n in ("q3", "q3first", "q35")}; base = {w: right(w, lambda t: V.K(V.answer(E.M[w][t]))) for w in SETS}
    for n in FILES: D[n] = {w: outputs(n, w) for w in SETS}
    print("alone (majority of 4; the 7B of 40):", {w: len(right(w, lambda t: maj(E.M[w][t]["c7"]))) for w in SETS}, "7B")
    for n in D: print(f"  {n:10s}", {w: (len(right(w, lambda t: maj(D[n][w].get(t, [])))), "right at least once", len({t for t in D[n][w] if E.R[w][t] in {V.K(o) for o in D[n][w][t] if o}})) for w in SETS if D[n][w]})
    d = lambda a, b: " ".join(sorted((t[5:] for t in a - b), key=int)) or "-"
    for n in FILES:
        for old, put in {"q3": lambda m, x: dict(m, q3=x, q3first=x), "q35": lambda m, x: dict(m, q35=x), "c7": lambda m, x: dict(m, c7=[o for o in x for _ in range(10)])}.items():
            r = {w: right(w, lambda t: V.K(V.answer(put(E.M[w][t], D[n][w].get(t, []))))) for w in SETS if D[n][w]}; tot = sum(map(len, r.values())) if len(r) == 2 else None
            print(f"  {n} in the place of {old:3s}: " + " | ".join(f"{w} {len(r[w])} (+{d(r[w], base[w])} | -{d(base[w], r[w])})" for w in r), f"| both {tot} (now 219)" if tot else "", "PASSES" if tot and tot >= (222 if n == "twil" else 223) and len(r["orig"]) >= 104 and len(r["style"]) >= 115 else "")
    full = [n for n in D if all(D[n].values())]
    with get_context("fork").Pool(8) as p:
        for names, r in p.imap(trio, [("q3", "q35")] + [c for c in combinations(full, 2) if not {"q3", "q3first"} == set(c) and set(c) & set(FILES)]): print(f"  learned, 7B + {' + '.join(names):22s} {r} both {sum(r.values())}", "PASSES" if sum(r.values()) >= 223 and r["orig"] >= 108 else "")
