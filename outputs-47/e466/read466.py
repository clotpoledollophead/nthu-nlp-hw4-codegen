"""User 12-27 17:0x: "check my test manually and see what sort of problems i get wrong".  Lists every test task with its description, calls, version 101's answer and the strongest other result,
sorted by how much of the evidence agrees with our answer, for reading by hand.  Only for finding the kinds of errors; nothing is changed because of it.
Kept sentences: agreement = mean share of our result over all stored program forms; exact ones: share of the plain completions.  Usage: read466.py kept|exact > file.
Generative AI usage: written with help from Claude."""
import contextlib, csv, glob, io, json, os, sys
WHICH = sys.argv[1]; csv.field_size_limit(10**9); O = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, O + "/night")
with contextlib.redirect_stdout(io.StringIO()): import eval445 as E
from score89 import total
K = lambda v: E.V.K(json.loads(v) if isinstance(v, str) else v)
T = {r["task_id"]: r for r in map(json.loads, open(O + "/../data/test.jsonl"))}; A = {r["task_id"]: r["outputs"] for r in csv.DictReader(open(O + "/submission-v101.csv"))}; raw = json.load(open(O + "/e466/raw466.json"))
F = [d for f in sorted(glob.glob(O + "/e4*/shares*.json")) for d in [json.load(open(f))] if isinstance(d, dict) and sum(k.startswith("test|") for k in d) > 100]
C = json.load(open(O + "/v89nb/cache/comp_test_v101.json"))
def alts(t):
    M, n = {}, 0
    for d in F:
        if f"test|{t}" in d:
            n += 1
            for r, x in d[f"test|{t}"].items(): M[r] = M.get(r, 0) + x
    return {r: x / n for r, x in M.items()} if n else {}
rows = []
for t, r in T.items():
    kept = raw[t][4]
    if (WHICH == "kept") != bool(kept): continue
    ours = K(A[t])
    if kept: M = alts(t); agree = M.get(ours, 0); other = max(((x, k) for k, x in M.items() if k != ours), default=(0, None))
    else:
        agree = raw[t][3]; cs = [(total(c, "J P R T G".split()), c["new"]) for k, c in C.items() if k.split("|")[0] == t and K(c["old"]) == ours and K(c["new"]) != ours]; best = max(cs, default=(None, None)); other = (best[0], K(best[1]) if best[1] else None)
    rows.append((agree, t, other))
s = lambda v, n: json.dumps(v, ensure_ascii=False)[:n]
for agree, t, (x, k) in sorted(rows, key=lambda r: r[0]):
    d = T[t]["prompt"].split("\n")[0].replace("Write a python function to ", "").replace("Write a function to ", "").replace("Write a function ", ""); sig = T[t]["prompt"].split("def ")[-1].strip().rstrip(":"); ours = json.loads(A[t])
    alt = json.loads(k) if k else None; i = next((i for i in range(len(ours)) if alt is not None and i < len(alt) and json.dumps(alt[i]) != json.dumps(ours[i])), 0)
    xs = "-" if x is None else f"{x:.2f}"
    print(f"{t[5:]:>3} {agree:.2f} | {d[:150]} | {sig[:44]} | {T[t]['inputs'][i][:70]} -> ours {s(ours[i], 60)} | other ({xs}) {s(alt[i], 60) if alt is not None and i < len(alt) else '-'}")
