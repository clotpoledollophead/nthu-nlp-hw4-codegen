"""Input for repeating V85's search prompt: the notebook's 7 tasks again with another seed (16 programs, read as two sets of 8), and the two validation tasks (595 and 617 with the
test-style wording). stab85.py prep | eval. Uses the notebook's own prompt and checks. Written with Claude."""
import json, os, re, sys
from collections import Counter
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; R = O.parent; S = H / "stab"
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(R / "data"), HW4_OUTPUT_DIR=str(H / "tmp"), HF_HUB_OFFLINE="1", CUDA_VISIBLE_DEVICES=""); os.environ.pop("HW4_REUSE_DIR", None); g = {"__name__": "nb"}
cells = [c for c in re.split(r"(?m)^# %%", (H / "nb85_src.py").read_text())[1:] if not c.startswith(" [markdown]")]
for c in cells:
    if "def sample_coder(" in c: break
    exec(c, g)
exec("MINIMUM_OPERATIONS = " + next(c for c in cells if "MINIMUM_OPERATIONS = " in c).split("MINIMUM_OPERATIONS = ")[1].split("minimum_tasks = ")[0], g)
RW = json.load(open(O / "val63/rewrites.json")); rows = {r["task_id"]: r for r in g["TASKS"] if r["inputs"] and g["MINIMUM_OPERATIONS"].search(r["prompt"].split("\n\nImplement")[0])}
for r in g["TRAIN"] + g["DEV"]:
    if r["task_id"] in RW:
        d, sep, rest = r["prompt"].partition("\n\nImplement"); new = g["clarify"]("Write a function to " + re.sub(r"^Write a (python )?function to ", "", RW[r["task_id"]]) + sep + rest)
        if g["MINIMUM_OPERATIONS"].search(new.split("\n\nImplement")[0]): rows["val/" + r["task_id"]] = dict(r, prompt=new)
if sys.argv[1] == "prep":
    # the two sets have different ids so that the worker treats them as separate prompts
    P = [(t if k == 0 else f"{t}#2", rows[t]) for t in rows for k in ((0,) if t.startswith("val/") else (0, 1))]
    (S / "in.jsonl").write_text("".join(json.dumps({"id": i, "messages": g["chat_search"](r), "n": 8}) + "\n" for i, r in P)); print(len(P), "prompts:", [i for i, _ in P])
    w = (H / "run_gen/qwen_worker.py").read_text(); assert w.count("seed=2026") == 1; (S / "worker.py").write_text(w.replace("seed=2026", "seed=2027")); print("worker with seed 2027 written")
else:
    ref = lambda r: [json.dumps(g["collect_outputs"](r, r["code"]))] if r.get("code") else None
    for l in open(S / "out.jsonl"):
        x = json.loads(l); r = rows[x["id"].split("#")[0]]; outs = list(g["sandbox_pool"].map(lambda t: json.dumps(g["search_outputs"](r, g["clean_code"](t, r))), x["texts"]))
        print(f"{x['id']:14}", " | ".join(f"{n}x {k[:60]}" for k, n in Counter(outs).most_common(4)), "| reference", (ref(r) or ["-"])[0][:60])
