"""V85 (prompts only) against V80: which answers differ, and for every task whose prompt changed, how many programs of each model give V80's answer now and before. V80's answers are
not gold labels. CPU only. Usage: compare85.py RUN_DIR WINNERS.json. Written with Claude."""
import csv, json, os, re, sys
from collections import Counter
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; R = O.parent; D = Path(sys.argv[1]).resolve(); csv.field_size_limit(10**9); W = json.load(open(sys.argv[2]))
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(R / "data"), HW4_OUTPUT_DIR=str(H / "tmp"), HF_HUB_OFFLINE="1", CUDA_VISIBLE_DEVICES=""); os.environ.pop("HW4_REUSE_DIR", None); g = {"__name__": "nb"}
for c in re.split(r"(?m)^# %%", (H / "nb85_src.py").read_text())[1:]:
    if c.startswith(" [markdown]"): continue
    if "def sample_coder(" in c: break
    exec(c, g)
rows = {r["task_id"]: r for r in g["TASKS"]}; J = lambda p: [json.loads(l) for l in open(p)]; F = {r["task_id"]: r["outputs"] for r in csv.DictReader(open(O / "submission-v80.csv"))}
N = {r["task_id"]: r["outputs"] for r in csv.DictReader(open(D / "submission.csv"))} if (D / "submission.csv").exists() else {t: json.dumps(v["outputs"]) for t, v in W.items() if t in F}
num = lambda v: float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else [num(x) for x in v] if isinstance(v, list) else {k: num(x) for k, x in v.items()} if isinstance(v, dict) else v
K = lambda s: json.dumps(num(json.loads(s)), sort_keys=True)
d = [t for t in F if K(F[t]) != K(N[t])]; print(len(N), "answers;", len(d), "differ from V80")
for t in d: print("  ", t, "|", " ".join(rows[t]["prompt"].split("\n\nImplement")[0].split())[17:170], "\n      V80:", F[t][:200], "\n      new:", N[t][:200])
changed = [t for t in rows if t in F and rows[t]["prompt"] != json.load(open(H / "w80.json"))[t]["prompt"]] if len(sys.argv) < 4 else sys.argv[3].split(",")
def outs(t, texts): return list(g["sandbox_pool"].map(lambda x: json.dumps(g["collect_outputs"](rows[t], g["clean_code"](x, rows[t]))), texts))
def pool(d):
    P = {}
    for f, n in (("coder_2026.jsonl", "7B"), ("coder_2027.jsonl", "7B"), ("qwen3_out.jsonl", "Qwen3 first"), ("repair1_out.jsonl", "Qwen3 repaired"), ("qwen35_out.jsonl", "Qwen3.5")):
        for r in J(d / f):
            t = (r.get("task_id") or r["id"]).split("|")[0]
            if t in changed: P.setdefault(t, {}).setdefault(n, []).extend(r.get("samples") or r["texts"])
    return P
new, old = pool(D), pool(O / "v80nb/reuse"); print("\nprograms that give V80's answer, before -> after the new wording")
for t in changed:
    s = []
    for n in ("7B", "Qwen3 first", "Qwen3 repaired", "Qwen3.5"):
        a, b = (sum(k != "[]" and K(k) == K(F[t]) for k in outs(t, P[t].get(n, []))) for P in (old, new)); s.append(f"{n} {a}/{len(old[t].get(n, []))} -> {b}/{len(new[t].get(n, []))}")
    print("  ", t, "|", " | ".join(s), "| final", "same" if t not in d else "DIFFERENT")
