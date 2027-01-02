"""Method audit (user's rule 12-23: no hard-coded algorithms written while reading the test; prompts and rule-based fixes in the voting are fine). For every output rule: which
test descriptions it matches and which answers of the 600 change without it. Uses the notebook's own rules on V77's saved samples. CPU only. Written with Claude."""
import csv, json, os, re, sys
from collections import Counter
from pathlib import Path
import try73 as T
csv.field_size_limit(10**9); O = Path(__file__).resolve().parents[1]; R = O.parent
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(R / "data"), HW4_OUTPUT_DIR=str(O / "v80/tmp"), HF_HUB_OFFLINE="1"); os.environ.pop("HW4_REUSE_DIR", None)
g = {"__name__": "nb"}; cells = [c for c in re.split(r"(?m)^# %%", (O / "v80nb/nb80_src.py").read_text())[1:] if not c.startswith(" [markdown]")]
for c in cells:
    if "def sample_coder(" in c: break
    exec(c, g)
for c in cells:
    if "SHAPE_RULES = []" in c: exec(c.split("\nmatches = {")[0], g)
P = json.load(open(O / "v77/pool_test.json")); F = {r["task_id"]: r["outputs"] for r in csv.DictReader(open(O / "submission-v77.csv"))}; rows = {r["task_id"]: r for r in g["TEST"]}
def KK(k):
    try: return T.K(json.loads(k))
    except OverflowError: return k
RULES = [f.__name__ for _, f, _ in g["SHAPE_RULES"]]; B = {}
for t, r in rows.items():
    m = [f.__name__ for p, f, _ in g["SHAPE_RULES"] if p.search(g["description"](r))]; B[t] = (m, {s: [g["broken_rules"](r, json.loads(x[0])) if x[0] and m else [] for x in P[t][s]] for s in ("c7", "q3", "q35")})
def vote(t, off=()):
    e = dict(P[t]); 
    for s in ("c7", "q3", "q35"): e[s] = [[x[0], any(b not in off for b in bs), x[2] if len(x) > 2 else False] for x, bs in zip(P[t][s], B[t][1][s])]
    v = T.base76(e)[0]; return KK(v) if v else None
if __name__ == "__main__":
    base = {t: vote(t) for t in rows}; print("vote with all rules equals V77 on", sum(base[t] == KK(F[t]) for t in rows), "of", len(rows), [t[5:] for t in rows if base[t] != KK(F[t])])
    for n in RULES:
        hit = [t for t in rows if n in B[t][0]]; ch = [t for t in hit if vote(t, (n,)) != base[t]]
        print(f"{n:26} matches {len(hit):3} | changes {len(ch)}: " + "; ".join(f"{t[5:]} {(vote(t, (n,)) or '-')[:46]} -> {base[t][:46]}" for t in ch) + (f" | only {hit[0][5:]}: {' '.join(g['description'](rows[hit[0]]).split())[:150]}" if len(hit) == 1 else ""))
    al = [t for t in rows if vote(t, tuple(RULES)) != base[t]]; print("without any rule:", len(al), "answers change:", [t[5:] for t in al])
