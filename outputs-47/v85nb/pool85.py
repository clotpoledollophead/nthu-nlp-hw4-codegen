"""New answers of the reworded tasks as they come in: how many programs give V80's answer (not a gold label), and what the others give. CPU only. Usage: pool85.py ANSWERS_DIR [TASKS]. Written with Claude."""
import csv, json, os, re, sys
from collections import Counter
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; R = O.parent; D = Path(sys.argv[1]).resolve(); csv.field_size_limit(10**9)
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(R / "data"), HW4_OUTPUT_DIR=str(H / "tmp"), HF_HUB_OFFLINE="1", CUDA_VISIBLE_DEVICES=""); os.environ.pop("HW4_REUSE_DIR", None); g = {"__name__": "nb"}
for c in re.split(r"(?m)^# %%", (H / "nb85_src.py").read_text())[1:]:
    if c.startswith(" [markdown]"): continue
    if "def sample_coder(" in c: break
    exec(c, g)
W = {r["task_id"]: r for r in g["TASKS"]}; F = {r["task_id"]: r["outputs"] for r in csv.DictReader(open(O / "submission-v80.csv"))}
num = lambda v: float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else [num(x) for x in v] if isinstance(v, list) else {k: num(x) for k, x in v.items()} if isinstance(v, dict) else v
K = lambda s: json.dumps(num(json.loads(s)), sort_keys=True); T = ["MBPP/" + t for t in (sys.argv[2] if len(sys.argv) > 2 else "709,490,391,243,906,951,534,857,104,374,387,411,26").split(",")]
P = {t: {} for t in T}
for f, n in (("coder_2026.jsonl", "7B"), ("coder_2027.jsonl", "7B"), ("qwen3_out.jsonl", "Qwen3 first"), ("repair1_out.jsonl", "Qwen3 repair1"), ("repair2_out.jsonl", "Qwen3 repair2"), ("qwen35_out.jsonl", "Qwen3.5")):
    for p in [D / f, *D.glob(f + ".*")]:
        for l in (open(p) if p.exists() else []):
            r = json.loads(l); t = (r.get("task_id") or r["id"]).split("|")[0]
            if t in P: P[t].setdefault(n, {})[r.get("task_id", r.get("id")) + f] = r.get("samples") or r["texts"]
for t in T:
    print(t[5:], "|", " ".join(W[t]["prompt"].split("\n\nImplement")[0].split())[17:150], "\n     V80:", F[t][:110])
    for n, S in P[t].items():
        x = [s for v in S.values() for s in v]; o = list(g["sandbox_pool"].map(lambda s: json.dumps(g["collect_outputs"](W[t], g["clean_code"](s, W[t]))), x)); ok = sum(k != "[]" and K(k) == K(F[t]) for k in o)
        print(f"     {n:14} {ok}/{len(o)} like V80", "| others: " + " | ".join(f"{m}x {k[:95]}" for k, m in Counter(k for k in o if k == "[]" or K(k) != K(F[t])).most_common(3)) if ok < len(o) else "")
