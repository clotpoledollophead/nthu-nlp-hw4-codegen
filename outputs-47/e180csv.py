"""E180: routed CSV. 53f's test pools (outputs-v21 V21 test files) with the routed test tasks (precise_router.detect)
replaced by the E180 seed-42 pools; same vote as 53f via sub142.py. Then: diff vs 53f, and on the changed tasks how
often each side matches the base model's confident predictions (pred160, min token log-prob > -0.05 / -0.1).
Usage: e180csv.py"""
# Generative AI usage: written with help from Claude (Anthropic).
import csv, json, os, subprocess, sys, ast
sys.path.insert(0, "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47"); from precise_router import detect
R = "/home/S115065538/nthu-nlp-hw4-codegen/"
T = {json.loads(l)["task_id"]: json.loads(l) for l in open(R + "data/test.jsonl")}
routed = {t for t, r in T.items() if detect(r["prompt"].split("\n\nImplement")[0])}
files = []
for base, m in (("raw-21_seed-coder-8b_test.jsonl", "sc"), ("raw-21_coder-7b_test.jsonl", "c7")):
    old = [json.loads(l) for l in open(R + "outputs-v21/" + base)]
    new = {json.loads(l)["task_id"]: json.loads(l) for l in open(R + f"outputs-21/raw-21_e180-{m}-s42.jsonl")}
    out = R + f"outputs-47/e180_routed_{m}_test.jsonl"
    with open(out, "w") as f:
        for r in old:
            f.write(json.dumps(new[r["task_id"]] if r["task_id"] in routed else r) + "\n")
    files.append(out)
env = dict(os.environ, PNONE="1", PRED="outputs-47/pred153_c7b.json", LAM="2", BOOLFIX="1",
           REPAIR="outputs-30/repair30_seed-coder-8b.json,outputs-30/repair30_coder-7b.json")
print(subprocess.run([R + ".venv5/bin/python", "outputs-47/sub142.py", "outputs-47/submission-53g.csv"] + files,
                     cwd=R, env=env, capture_output=True, text=True).stdout.strip().splitlines()[-1])
a = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(R + "outputs-47/submission-53f.csv"))}
b = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(R + "outputs-47/submission-53g.csv"))}
P = json.load(open(R + "outputs-47/pred160_c7b_lp.json"))
nb = lambda v: int(v) if isinstance(v, bool) else [nb(x) for x in v] if isinstance(v, (list, tuple)) else v
diff = [t for t in a if a[t] != b[t]]
print(f"routed test tasks {len(routed)}; 53g differs from 53f on {len(diff)} (all routed: {all(t in routed for t in diff)})")
for th in (-0.05, -0.1):
    sa = sb = n = 0
    for t in diff:
        for j, x in enumerate(P.get(t, [])):
            if x[3] <= th: continue
            try: p = nb(ast.literal_eval(x[0]))
            except Exception: continue
            n += 1
            sa += j < len(a[t]) and json.dumps(nb(a[t][j])) == json.dumps(p)
            sb += j < len(b[t]) and json.dumps(nb(b[t][j])) == json.dumps(p)
    print(f"confident predictions (lp > {th}) on changed tasks: {n} calls; match 53f {sa}, match 53g {sb}")
for t in diff:
    print(f"\n{t}: {T[t]['prompt'].split(chr(10) + chr(10) + 'Implement')[0]}\n  inputs {T[t]['inputs'][0][:80]} ...\n  53f {json.dumps(a[t])[:150]}\n  53g {json.dumps(b[t])[:150]}")
