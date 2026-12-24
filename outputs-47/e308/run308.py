"""E308, step 2: steps 1-5 of version 89's notebook on the practice set (the 242 exact test descriptions that Qwen3.5-9B really turned back into short sentences, kept308.json; only these are ever scored). The notebook's own code runs unchanged; only the data folder is another one and the 7B's
40 chat answers come from vLLM (chat251.py, same settings). Stages: prep (CPU) -> data/, coder_in.jsonl;   a (GPU) -> Qwen3-8B's answers and repairs;   b (GPU) -> Qwen3.5-9B's answers;   vote (CPU) -> the result of step 5 and all programs go into
v89nb/cache/lab89.json as the set "short2" (reference = version 89's answer for the exact description), so that collect89.py and score89.py can use it like the labelled sets. Usage: run308.py STAGE. Written with Claude."""
import csv, json, os, re, shutil, sys
from pathlib import Path
STAGE = sys.argv[1]; H = Path(__file__).resolve().parent; O = H.parent; R = O.parent; D, RUN = H / "data", H / "run"; csv.field_size_limit(10 ** 9); J = lambda p: [json.loads(l) for l in open(p, encoding="utf-8-sig") if l.strip()]
SHORT = json.load(open(H / "short308.json")); KEPT = set(json.load(open(H / "kept308.json"))); SHORT = {t: x for t, x in SHORT.items() if t in KEPT}; DEVI = {r["task_id"] for r in J(R / "data/dev.jsonl")}
if STAGE == "prep":
    D.mkdir(exist_ok=True); RUN.mkdir(exist_ok=True); [shutil.copyfile(R / "data" / f, D / f) for f in ("train.jsonl", "dev.jsonl")]
    T = [dict(r, prompt=SHORT[r["task_id"]] + "\n\nImplement" + r["prompt"].split("\n\nImplement", 1)[1]) for r in J(R / "data/test.jsonl") if r["task_id"] in SHORT]; (D / "test.jsonl").write_text("".join(json.dumps(r) + "\n" for r in T))
    rows = list(csv.DictReader(open(R / "data/sample_submission.csv", encoding="utf-8-sig"))); keep = {r["task_id"] for r in T}
    with open(D / "sample_submission.csv", "w", newline="") as f: w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(r for r in rows if r["task_id"] in keep)
    for f in ("coder_2026", "coder_2027", "qwen3_out", "repair1_out", "repair2_out", "qwen35_out", "check_out"):  # the dev tasks' answers are known, the test tasks are new
        (RUN / f"{f}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in J(O / f"v89nb/reuse_final/{f}.jsonl") if (r.get("task_id") or r["id"].split("|")[0]) in DEVI))
if STAGE == "a" and not any(r["task_id"] not in DEVI for r in J(RUN / "coder_2026.jsonl")):
    A = {r["id"]: r["texts"] for r in J(H / "coder_out.jsonl")}
    for f, s in (("coder_2026", 0), ("coder_2027", 20)):
        with open(RUN / f"{f}.jsonl", "a") as out: [out.write(json.dumps({"task_id": t, "samples": x[s:s + 20]}) + "\n") for t, x in A.items()]
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(D), HW4_OUTPUT_DIR=str(RUN), HF_HUB_OFFLINE="1", HW4_VLLM_PYTHON=str(R / ".venv-vllm/bin/python")); os.environ.pop("HW4_REUSE_DIR", None)
cells = [c for c in re.split(r"(?m)^# %%", (O / "v89nb/nb89_src.py").read_text())[1:] if not c.startswith(" [markdown]")]; g = {"__name__": "nb"}; run = lambda c: exec(compile(c, "cell", "exec"), g)
for c in cells:
    if "def sample_coder(" in c:
        if STAGE == "prep": break
        if STAGE == "b": c = c[:c.index("N_CODER = ")]
    if "QWEN3_CODES = QWEN3_FIRST = first_answers(" in c and STAGE == "b": c = c[:c.index("def agreement(row):")]
    if 'QWEN35_CODES = first_answers("qwen35", QWEN35)' in c and STAGE == "a": break
    if "CHECKS = run_qwen(" in c: break
    if "def reasoning_agreement(row)" in c and STAGE == "b": break
    run(c)
if STAGE == "prep":
    n = 0
    with open(H / "coder_in.jsonl", "w") as f:
        for r in g["TEST"]: f.write(json.dumps({"id": r["task_id"], "prompt": g["chat_coder"](r), "n": 40}) + "\n"); n += 1
    print(n, "practice tasks"); print(g["chat_coder"](g["TEST"][5])[-1]["content"])
if STAGE == "vote":
    old = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(O / "submission-v89.csv"))}; F = O / "v89nb/cache/lab89.json"; S = json.load(open(F)); shutil.copyfile(F, O / "v89nb/cache/lab89_before308.json") if "short2" not in S else None
    key = lambda o: json.dumps(o, sort_keys=True); S["short2"] = {r["task_id"]: {"prompt": r["prompt"], "answer": g["VOTED"][r["task_id"]][1], "ref": old[r["task_id"]], "c7": g["CODER_CODES"][r["task_id"]], "q3": g["QWEN3_CODES"][r["task_id"]], "q3first": g["QWEN3_FIRST"][r["task_id"]], "q35": g["QWEN35_CODES"][r["task_id"]]} for r in g["TEST"]}
    tmp = F.with_suffix(".new"); tmp.write_text(json.dumps(S)); os.replace(tmp, F); num = lambda v: float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and abs(v) < 1e300 else [num(x) for x in v] if isinstance(v, list) else {k: num(x) for k, x in v.items()} if isinstance(v, dict) else v
    ok = sum(key(num(x["answer"])) == key(num(x["ref"])) for x in S["short2"].values()); print("vote right on", ok, "of", len(S["short2"]), "practice tasks")
