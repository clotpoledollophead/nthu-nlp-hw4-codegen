"""E436: writes the complete submission files that use Coder-7B's programs after solved tasks of the same style (the user asked for the csv, 12-26 11:39).
  main  = version 101's decision for the short descriptions with P = (6 x six old forms + 3 x E426 + 3 x same style) / 12, everything else as in version 101 (exact descriptions, step 9b, yes/no check);
  loose = the same file, but a short description that the main rule leaves unchanged takes the result that the forms GROUP prefer by at least 0.3 on average, if the comparison is not clearly against it (J > -0.5) (the rule of E433 word for word, only with other forms).
No task numbers, no leaderboard scores, no reference answers of the test. Usage: version436.py main|loose GROUP OUT.csv    GROUP same | near+same | zh | near+zh | near+same+zh. Generative AI usage: written with help from Claude."""
import csv, json, math, os, sys
KINDV, GROUPV, OUTV = sys.argv[1], sys.argv[2], os.path.abspath(sys.argv[3]); HV = os.path.dirname(os.path.abspath(__file__)); OV = os.path.dirname(HV); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{OV}/v89nb"); csv.field_size_limit(10**9)
from score89 import BE, V, signal, lo, SAME
LABV = json.load(open(f"{OV}/v89nb/cache/lab89.json")); OWNV = json.load(open(f"{OV}/v89nb/own89.json")); KV = lambda v: V.K(json.loads(v) if isinstance(v, str) else v); KEEPV = set(json.load(open(f"{OV}/e308/kept308_form.json"))) - {f"MBPP/{x}" for x in "143 159 452 857 838".split()}
SETS = {"near": [f"e426/shares_{f}.json" for f in ("header", "page", "middle")], "same": [f"e436/shares_same_{f}.json" for f in ("header", "page")], "zh": [f"e437/shares_zh_{f}.json" for f in ("header", "page")]}; GV = [[json.load(open(f"{OV}/{f}")) for f in SETS[x]] for x in GROUPV.split("+")]
def lead(m, t, c):  # mean over the groups of the mean over their forms
    v = []
    for G in GV:
        g = [s.get(f"{m}|{t}") for s in G]
        if None in g: return None
        v.append(sum(x.get(KV(c["new"]), 0) - x.get(KV(c["old"]), 0) for x in g) / len(g))
    return sum(v) / len(v)
def load(m):
    tag = {"test": "_v101", "orig": "_v101", "short2": "_ek"}[m]; D = json.load(open(f"{OV}/v89nb/cache/comp_{m}{tag}.json")); return {k: c for k, c in D.items() if (m != "short2" or k.split("|")[0] in KEEPV) and (m != "test" or OWNV[k.split("|")[0]])}
NEARV = [json.load(open(f"{OV}/{f}")) for f in SETS["near"]]; SAMEV = GV[GROUPV.split("+").index("same")] if "same" in GROUPV.split("+") else GV[-1]
def plain12(m, t, c):
    a, b = [[x.get(f"{m}|{t}", {}).get(KV(c["new"]), 0) - x.get(f"{m}|{t}", {}).get(KV(c["old"]), 0) for x in G] for G in (NEARV, SAMEV)]; return (6 * c["plain"] + sum(a) + 3 * sum(b) / len(b)) / 12
def main_rule(m, D):
    best = {}
    for k, c in D.items():
        t = k.split("|")[0]; p, s = plain12(m, t, c), [signal(c, x) for x in ("J", "T")]
        if p <= 0 or any(v is None or v <= 0 for v in s): continue
        e = (lo(p) + SAME * sum(map(lo, s))) * 3 / (1 + SAME * 2)
        if e >= math.log(3) and e > best.get(t, (-9,))[0]: best[t] = (e, c)
    return {t: c for t, (e, c) in best.items()}
def loose_rule(m, D):
    best = {}
    for k, c in D.items():
        t = k.split("|")[0]; p, j = lead(m, t, c), signal(c, "J")
        if p is not None and j is not None and p >= 0.3 and j > -0.5 and p > best.get(t, (-9,))[0]: best[t] = (p, c)
    return {t: c for t, (p, c) in best.items()}
kind = lambda m, t, c: "right" if KV(c["new"]) == KV(LABV[m][t]["ref"]) else "wrong" if KV(c["old"]) == KV(LABV[m][t]["ref"]) else "neither"
for m in ("orig", "short2"):
    D = load(m); a, b = main_rule(m, D), loose_rule(m, D); ok = lambda t: m != "orig" or t not in BE
    print(m, "main rule:", sorted((kind(m, t, c), t[5:]) for t, c in a.items() if ok(t)), "| added by the looser rule:" if KINDV == "loose" else "", sorted((kind(m, t, c), t[5:]) for t, c in b.items() if t not in a and ok(t)) if KINDV == "loose" else "")
rows = list(csv.DictReader(open(f"{OV}/submission-v101.csv"))); base = {r["task_id"]: r["outputs"] for r in rows}; D = load("test"); a = main_rule("test", D); old = {k.split("|")[0]: c["old"] for k, c in D.items()}; new = {}
for t, c in a.items(): new[t] = c["outputs"]
if KINDV == "loose": new.update({t: c["outputs"] for t, c in loose_rule("test", D).items() if t not in a and KV(base[t]) == KV(old[t])})
back = [t for t in old if t not in new and KV(base[t]) != KV(old[t])]; print("test: changed by the main rule", sorted(t[5:] for t in a), "| other changes of version 101 that stay (step 9b, yes/no check):", sorted(t[5:] for t in back))
with open(OUTV, "w", newline="") as f: z = csv.DictWriter(f, fieldnames=rows[0].keys()); z.writeheader(); z.writerows({**r, "outputs": json.dumps(new[r["task_id"]])} if r["task_id"] in new and KV(new[r["task_id"]]) != KV(r["outputs"]) else r for r in rows)
out = {r["task_id"]: r["outputs"] for r in csv.DictReader(open(OUTV))}; diff = [t for t in out if KV(out[t]) != KV(base[t])]; print(OUTV, len(out), "rows;", len(diff), "answers differ from version 101")
for t in diff: print("  ", t, base[t][:110], "->", out[t][:110], "| J", round(signal(next(c for k, c in D.items() if k.split("|")[0] == t and KV(c["outputs"]) == KV(out[t])), "J"), 2))
