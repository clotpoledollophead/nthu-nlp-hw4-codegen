"""Run all programs of an answers folder once and keep their outputs, so that later analysis runs need not run them again. The official notebook never uses this cache.
Usage: cache85.py ANSWERS_DIR PART PARTS -> cache/<folder>_<part>.jsonl. CPU only. Written with Claude."""
import json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
H = Path(__file__).resolve().parent; R = H.parents[1]; D, part, parts = Path(sys.argv[1]).resolve(), int(sys.argv[2]), int(sys.argv[3])
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(R / "data"), HW4_OUTPUT_DIR=str(H / "tmp"), HF_HUB_OFFLINE="1", CUDA_VISIBLE_DEVICES=""); os.environ.pop("HW4_REUSE_DIR", None); g = {"__name__": "nb"}
for c in re.split(r"(?m)^# %%", (H / "nb85_src.py").read_text())[1:]:
    if c.startswith(" [markdown]"): continue
    if "def sample_coder(" in c: break
    exec(c, g)
    if "def collect_outputs(" in c:  # note the programs that only finish with the larger limits
        x = c[c.index("def collect_outputs("):c.index("def call_results(")]; line = "\n" + " " * 16 + "return values\n"; assert x.count(line) == 1
        g["SLOW"] = set(); exec(x.replace(line, "\n" + " " * 16 + "(SLOW.add((row['task_id'], code)) if limits is LARGE_LIMITS else None)" + line), g)
W = {r["task_id"]: r for r in g["TASKS"]}; mine = set(list(W)[part::parts]); seen = {}
for p in sorted((H / "cache").glob("*.jsonl")):
    for l in open(p): r = json.loads(l); seen[r[0], r[1]] = 1
jobs = {}
for f in ("coder_2026.jsonl", "coder_2027.jsonl", "qwen3_out.jsonl", "repair1_out.jsonl", "repair2_out.jsonl", "qwen35_out.jsonl", "check_out.jsonl"):
    for l in open(D / f):
        r = json.loads(l); t = (r.get("task_id") or r["id"]).split("|")[0]
        if t in mine:
            for s in r.get("samples") or r["texts"]:
                c = g["clean_code"](s, W[t])
                if (t, c) not in seen: jobs[t, c] = 1
with ThreadPoolExecutor(6) as ex: outs = list(ex.map(lambda j: g["collect_outputs"](W[j[0]], j[1]), jobs))
(H / f"cache/{D.name}_{part}.jsonl").write_text("".join(json.dumps([t, c, o, (t, c) in g["SLOW"]]) + "\n" for (t, c), o in zip(jobs, outs))); print(f"part {part}: {len(jobs)} programs")
