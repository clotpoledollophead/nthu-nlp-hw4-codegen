"""Idea S, part 3: test tasks where the panel disagrees with V77 (panel_test.json). Seed-Coder 40 samples; five smaller sets of 9.
panel79c.py [min_share]. Prints: task, original wording?, V77's answer, the panel's answer and its votes. Written with Claude."""
import csv, json, sys
from collections import Counter
from pathlib import Path
O = Path(__file__).resolve().parents[1]; csv.field_size_limit(10**9); sys.path.insert(0, str(Path(__file__).resolve().parent))
import try73 as T, style79 as S
_c = T.canon
def canon(v):  # integers too large for a float stay as text
    if isinstance(v, int) and not isinstance(v, bool) and abs(v) > 10**300: return str(v)[:60]
    if isinstance(v, list): return [canon(x) for x in v]
    return {k: canon(x) for k, x in v.items()} if isinstance(v, dict) else _c(v)
T.canon = canon
P = json.load(open(O / "v78/panel_test.json")); lo = float(sys.argv[1]) if len(sys.argv) > 1 else 0.5
V = {r["task_id"]: r for r in csv.DictReader(open(O / "submission-v77.csv"))}; col = [c for c in next(iter(V.values())) if c != "task_id"][0]
norm = lambda s: T.K(json.loads(s))
def same(a, b):
    try: return norm(a) == norm(b)
    except Exception: return a == b
rows = []
for t, e in P.items():
    if t not in V: continue
    v = V[t][col]; s = [x for x in e.get("seed-8b", []) if x]
    if not s: rows.append((0, t, "", 0, 0)); continue
    a, n = Counter(s).most_common(1)[0]
    if not same(a, v): rows.append((n / len(s), t, a, n, len(s)))
rows.sort(reverse=True); print(len(rows), "tasks where the Seed-Coder majority is not V77's answer; share >=", lo, ":", sum(r[0] >= lo for r in rows))
for sh, t, a, n, m in rows:
    if sh < lo: continue
    e = P[t]; oth = {k: sum(same(x, a) for x in x9 if x) for k, x9 in e.items() if k != "seed-8b"}; o77 = {k: sum(same(x, V[t][col]) for x in x9 if x) for k, x9 in e.items()}
    print(f"\n{t} seed {n}/{m} orig={S.original(S.D(S.test[t])) > 0 if t in S.test else '?'} | others for it {oth} | for V77 {o77}\n  {S.D(S.test[t])[:260] if t in S.test else ''}\n  V77   {V[t][col][:230]}\n  panel {a[:230]}")
