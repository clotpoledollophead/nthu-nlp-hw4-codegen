"""Anonymous reading of the test answers that rule M2 would change: description, calls and both results in random order; the key goes to read/key_m2.json. Generative AI usage: written with help from Claude."""
import json, os, random, runpy, sys, io, contextlib
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(H); sys.argv = ["m2_430.py"]
with contextlib.redirect_stdout(io.StringIO()): g = runpy.run_path(f"{H}/m2_430.py")
ch = g["changes"]("test", {t: g["KM"](o) for t, o in g["SUBM"].items() if g["OWNM"][t]}); R = {json.loads(l)["task_id"]: json.loads(l) for l in open(f"{O}/../data/test.jsonl")}
second = {}
import csv; csv.field_size_limit(10**9); second = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(f"{O}/e420/second101_order.csv"))}
rng = random.Random(4302); key = {}; L = sorted(ch); rng.shuffle(L); norm = lambda o: json.dumps(json.loads(json.dumps(o), parse_int=float))
print(len(L), "test answers would change")
for t in L:
    two = [("old", g["SUBM"][t]), ("new", ch[t][2]["outputs"])]; rng.shuffle(two); key[t] = [w for w, _ in two]; r = R[t]
    print("=" * 30, t); print(r["prompt"].strip()[:600]); [print(f"   {i[:160]}\n      A: {norm(a)[:200]}\n      B: {norm(b)[:200]}") for i, a, b in zip(r["inputs"], two[0][1], two[1][1])]
json.dump({"key": key, "lead": {t: ch[t][0] for t in L}, "j": {t: ch[t][1] for t in L}, "already in the second file": [t for t in L if norm(second[t]) == norm(ch[t][2]["outputs"])]}, open(f"{H}/read/key_m2.json", "w"))
