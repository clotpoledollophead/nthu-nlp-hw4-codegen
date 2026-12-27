"""E466 side search (user, 12-27 16:3x: "search for a version 102 that must work"): for every kept test sentence and every other result, which kinds of evidence prefer it to version 101's answer?
Families: programs of Coder-7B, of Qwen3.5-9B, of Qwen3-8B (all stored forms with test shares, mean share minus ours), J, T (slower look), P9.  Only a listing; nothing is changed because of it.
Generative AI usage: written with help from Claude."""
import contextlib, csv, glob, io, json, os, sys
csv.field_size_limit(10**9); O = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, O + "/night")
with contextlib.redirect_stdout(io.StringIO()): import eval445 as E
K = lambda v: E.V.K(json.loads(v) if isinstance(v, str) else v)
A = {r["task_id"]: K(r["outputs"]) for r in csv.DictReader(open(O + "/submission-v101.csv"))}; raw = json.load(open(O + "/e466/raw466.json")); kept = [t for t, x in raw.items() if x[4]]
F = {}
for f in sorted(glob.glob(O + "/e4*/shares*.json")):
    d = json.load(open(f))
    if isinstance(d, dict) and sum(k.startswith("test|") for k in d) > 100: F[f.split("outputs-47/")[1]] = d
fam = lambda n: "Q35" if n.endswith("35.json") else "Q3" if n.endswith("3.json") else "C7"
print(len(F), "forms:", {g: sum(fam(n) == g for n in F) for g in ("C7", "Q35", "Q3")})
P9 = {(k.split("|")[0], K(c["new"])): c["plain"] for k, c in json.load(open(O + "/v89nb/cache/comp_test_bP9.json")).items()}
JT = {}
for k, c in E.OLD["test"].items():
    t = k.split("|")[0]
    if K(c["old"]) == A[t]: f = E.F_old["test"][k]; JT[t, K(c["new"])] = (f["J"], f["T"], P9.get((t, K(c["new"]))))
rows = []
for t in kept:
    M = {}
    for g in ("C7", "Q35", "Q3"):
        ns = [n for n in F if fam(n) == g and f"test|{t}" in F[n]]
        for n in ns:
            for r, x in F[n][f"test|{t}"].items(): M.setdefault(r, {}).setdefault(g, 0); M[r][g] += x / len(ns)
    for r, d in M.items():
        if r == A[t]: continue
        diff = {g: d.get(g, 0) - M.get(A[t], {}).get(g, 0) for g in ("C7", "Q35", "Q3")}; j, th, p = JT.get((t, r), (None, None, None))
        votes = [x > 0 for x in diff.values()] + [x is not None and x > 0 for x in (j, th, p)]
        if sum(votes) >= 4: rows.append((sum(votes), t, diff, j, th, p, r))
f = lambda x: "  -- " if x is None else f"{x:+.2f}"
print("other results that at least 4 of the 6 kinds prefer (programs 7B, 9B, 8B, then J, T, P9):")
for n, t, d, j, th, p, r in sorted(rows, key=lambda x: (-x[0], int(x[1][5:]))): print(f"  {n}/6 {t[5:]:4} 7B {d['C7']:+.2f} 9B {d['Q35']:+.2f} 8B {d['Q3']:+.2f} J {f(j)} T {f(th)} P9 {f(p)} | {r[:70]} | ours {A[t][:50]}")
print("all six:", [t[5:] for n, t, *_ in rows if n == 6] or "none")
