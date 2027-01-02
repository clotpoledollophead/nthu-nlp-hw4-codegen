"""Before/after of the wording fixes: how many saved samples give V77's final answer with the original and with the reworded
description. 'Final answer' is not a gold label. Uses the notebook's own sandbox and cleaning code. Written with Claude."""
import csv, json, os, re, sys
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(O.parent / "data"), HW4_OUTPUT_DIR=str(H / "run_wording"), CUDA_VISIBLE_DEVICES="")
os.environ.pop("HW4_REUSE_DIR", None)
g = {"__name__": "nb"}
for c in re.split(r"(?m)^# %%", (H / "nb77_src.py").read_text())[1:]:
    if c.startswith(" [markdown]"): continue
    if "def sample_coder(" in c: break
    exec(c, g)
final = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(O / "submission-v77.csv"))}
J = lambda p: [json.loads(l) for l in open(p)]
def load(d, coder, q3, q35):
    s = {}
    for f in coder:
        for x in J(O / d / f): s.setdefault(x["task_id"], {}).setdefault("7B", []).extend(x["samples"])
    for name, f in (("Qwen3-8B", q3), ("Qwen3.5-9B", q35)):
        for x in J(O / d / f): s.setdefault(x["id"], {})[name] = x["texts"]
    return s
pools = {"V61 (original wording; 128/241/452 too)": None, "V69": load("v69", ("s2_2026.jsonl", "s2_2027.jsonl"), "q4_out.jsonl", "q35.jsonl"),
         "V77": load("v77v", ("s2_2026.jsonl", "s2_2027.jsonl"), "q4_out.jsonl", "q35.jsonl")}
v61 = load("v61", ("s2_2026.jsonl", "s2_2027.jsonl"), "q4_out.jsonl", "../v65/q4_out.jsonl") if (O / "v61/s2_2026.jsonl").exists() else {}
pools["V61 (original wording; 128/241/452 too)"] = v61
key = lambda o: json.dumps(o, sort_keys=True)
rows = {r["task_id"]: r for r in g["TEST"]}
final["MBPP/838"] = [1, 2, 0]  # the submitted [-1, 1, 0] is wrong by the description (exhaustive search); count the right answer instead
fixes = {d: {x["id"]: x["texts"][0] for x in J(O / d / "q5_out.jsonl")} for d in ("v61", "v69", "v77v")}
for t in ("128", "241", "452", "652", "218", "899", "838", "907"):
    row = rows["MBPP/" + t]; print(t, "final", key(final[row["task_id"]])[:110])
    for name, pool in pools.items():
        s = pool.get(row["task_id"], {}); parts = []
        for m, texts in s.items():
            outs = g["run_codes"](row, [g["clean_code"](x, row) for x in texts]); parts.append(f"{m} {sum(bool(o) and key(g['tidy'](row, o) if 'tidy' in g else o) == key(final[row['task_id']]) for o in outs)}/{len(texts)}")
        d = {"V69": "v69", "V77": "v77v"}.get(name, "v61"); q = [fixes[d].get(f"{row['task_id']}|{j}") for j in range(4)]
        if any(q):
            outs = g["run_codes"](row, [g["clean_code"](x, row) for x in q if x]); parts.append(f"Qwen3-8B repaired {sum(bool(o) and key(o) == key(final[row['task_id']]) for o in outs)}/{len(outs)}")
        print("   ", name, "|", ", ".join(parts))
