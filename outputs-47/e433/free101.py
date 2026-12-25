"""E433: a complete version with a looser general rule for the short descriptions, for a submission that would otherwise expire and as a possible second final file. The main rule stays; a short description that it leaves unchanged takes the result that Coder-7B's three forms with solved tasks in front (E426) prefer by at least 0.3, if the comparison is not clearly against it (J > -0.5).
No task numbers, no leaderboard scores, no reference answers of the test. Usage: free101.py BASE.csv OUT.csv. Generative AI usage: written with help from Claude."""
import csv, json, math, os, sys
BASE, OUT = map(os.path.abspath, sys.argv[1:3]); HG = os.path.dirname(os.path.abspath(__file__)); OG = os.path.dirname(HG); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{OG}/v89nb"); csv.field_size_limit(10**9)
from score89 import BE, V, signal, lo, SAME
LABG = json.load(open(f"{OG}/v89nb/cache/lab89.json")); OWNG = json.load(open(f"{OG}/v89nb/own89.json")); KEEPG = set(json.load(open(f"{OG}/e308/kept308_form.json"))) - {f"MBPP/{x}" for x in "143 159 452 857 838".split()}; KG = lambda v: V.K(json.loads(v) if isinstance(v, str) else v)
def load(m, tag): return {k: c for k, c in json.load(open(f"{OG}/v89nb/cache/comp_{m}{tag}.json")).items() if (m != "short2" or k.split("|")[0] in KEEPG) and (m != "test" or OWNG[k.split("|")[0]])}
def main_rule(D):
    best = {}
    for k, c in D.items():
        s = [signal(c, x) for x in ("J", "T")]; p = signal(c, "P")
        if p is None or p <= 0 or any(v is None or v <= 0 for v in s): continue
        e = (lo(p) + SAME * sum(map(lo, s))) * 3 / (1 + SAME * 2)
        if e >= math.log(3) and e > best.get(k.split("|")[0], (-9,))[0]: best[k.split("|")[0]] = (e, c)
    return {t: c for t, (e, c) in best.items()}
def loose_rule(D):
    best = {}
    for k, c in D.items():
        p, j = signal(c, "P"), signal(c, "J")
        if p is not None and j is not None and p >= 0.3 and j > -0.5 and p > best.get(k.split("|")[0], (-9,))[0]: best[k.split("|")[0]] = (p, c)
    return {t: c for t, (p, c) in best.items()}
for m, tag in (("orig", "_v101"), ("short2", "_ek")):
    a, b = main_rule(load(m, tag)), loose_rule(load(m, "_bP3")); kind = lambda t, c: "right" if KG(c["new"]) == KG(LABG[m][t]["ref"]) else "wrong" if KG(c["old"]) == KG(LABG[m][t]["ref"]) else "neither"
    print(m, "main rule:", sorted((kind(t, c), t[5:]) for t, c in a.items() if m != "orig" or t not in BE), "| added by the looser rule:", sorted((kind(t, c), t[5:]) for t, c in b.items() if t not in a and (m != "orig" or t not in BE)))
rows = list(csv.DictReader(open(BASE))); first = {r["task_id"]: r["outputs"] for r in csv.DictReader(open(f"{OG}/submission-v101.csv"))}; base = {r["task_id"]: r["outputs"] for r in rows}; new = {t: c for t, c in loose_rule(load("test", "_bP3")).items() if KG(first[t]) == KG(c["old"])}  # the main rule left the answer unchanged
with open(OUT, "w", newline="") as f: z = csv.DictWriter(f, fieldnames=rows[0].keys()); z.writeheader(); z.writerows({**r, "outputs": json.dumps(new[r["task_id"]]["outputs"])} if r["task_id"] in new else r for r in rows)
out = {r["task_id"]: r["outputs"] for r in csv.DictReader(open(OUT))}; print(len(out), "rows; different from version 101:")
for t in out:
    if KG(out[t]) != KG(first[t]): print("  ", t, first[t][:110], "->", out[t][:110], "| in the base file already" if KG(base[t]) == KG(out[t]) else "| new")
