"""E182: methods on the 31 dev tasks only (data/dev.jsonl), same scoring as e176grid47.
Usage: e182dev47.py SC_FILE C7_FILE LABEL SEED ...   prints V21 / 44f / 53c vote rules on that pool."""
# Generative AI usage: written with help from Claude (Anthropic).
import sys, os, json
SC, C7, LABEL = sys.argv[1:4]; MYSEEDS = [int(a) for a in sys.argv[4:]]; sys.argv = sys.argv[:1]
os.environ["SC_FILE"], os.environ["C7_FILE"] = SC, C7
src = open("/home/S115065538/nthu-nlp-hw4-codegen/outputs-47/e176grid47.py").read().split("BASE = (")[0]
exec(src)
DEV = {json.loads(l)["task_id"] for l in open(ROOT / "data" / "dev.jsonl")}
rows = {t: r for t, r in rows.items() if t in DEV}
RULES = {"V21": (0, 1, 1, 1, 1), "44f": (0, 0.1, 0.5, 1, 1), "53c": (2, 0.1, 0.5, 1, 1)}
res = {k: [] for k in RULES}
for s in MYSEEDS:
    p = prepare(s)
    for k, prm in RULES.items(): res[k].append(score(p, *prm))
for k, v in res.items():
    print(f"{LABEL} | {k} | {len(rows)} dev tasks | {v} | avg {sum(v) / len(v):.2f}", flush=True)
