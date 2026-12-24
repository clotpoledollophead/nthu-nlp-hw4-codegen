"""E350, step 2: the steps of the pipeline on the practice set for exact descriptions (exact350.json; the right results are those of the program for which the sentence was written, refs350.json). The notebook's own code runs unchanged except that Qwen3-8B does not repair its
programs (saves an hour); only the data folder is another one and the 7B's 40 chat answers come from vLLM (chat251.py, same settings). Stages: prep (CPU) -> data/, coder_in.jsonl and a first entry "exact2" in v89nb/cache/lab89.json (prompts only);
a (GPU) -> Qwen3-8B's answers;   b (GPU) -> Qwen3.5-9B's answers;   vote (CPU) -> the result of step 5 and all programs in the entry "exact2", so that collect89.py can use it like the labelled exact descriptions. Usage: run350.py STAGE. Written with Claude."""
import csv, json, os, re, shutil, sys
from pathlib import Path
STAGE = sys.argv[1]; H = Path(__file__).resolve().parent; O = H.parent; R = O.parent; D, RUN = H / "data", H / "run"; csv.field_size_limit(10 ** 9); J = lambda p: [json.loads(l) for l in open(p, encoding="utf-8-sig") if l.strip()]
NEW = json.load(open(H / "exact350.json")); REF = json.load(open(H / "refs350.json")); DEVI = {r["task_id"] for r in J(R / "data/dev.jsonl")}; LAB = O / "v89nb/cache/lab89.json"
def put(entry): S = json.load(open(LAB)); S["exact2"] = entry; tmp = LAB.with_suffix(".new350"); tmp.write_text(json.dumps(S)); os.replace(tmp, LAB)
if STAGE == "prep":
    D.mkdir(exist_ok=True); RUN.mkdir(exist_ok=True); [shutil.copyfile(R / "data" / f, D / f) for f in ("train.jsonl", "dev.jsonl")]
    T = [dict(r, prompt=NEW[r["task_id"]] + "\n\nImplement" + r["prompt"].split("\n\nImplement", 1)[1]) for r in J(R / "data/test.jsonl") if r["task_id"] in NEW]; (D / "test.jsonl").write_text("".join(json.dumps(r) + "\n" for r in T))
    rows = list(csv.DictReader(open(R / "data/sample_submission.csv", encoding="utf-8-sig"))); keep = {r["task_id"] for r in T}
    with open(D / "sample_submission.csv", "w", newline="") as f: w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(r for r in rows if r["task_id"] in keep)
    for f in ("coder_2026", "coder_2027", "qwen3_out", "qwen35_out", "check_out"):  # the dev tasks' answers are known, the practice tasks are new
        (RUN / f"{f}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in J(O / f"v89nb/reuse_final/{f}.jsonl") if (r.get("task_id") or r["id"].split("|")[0]) in DEVI))
    if not (O / "v89nb/cache/lab89_before350.json").exists(): shutil.copyfile(LAB, O / "v89nb/cache/lab89_before350.json")
    put({r["task_id"]: {"prompt": r["prompt"], "answer": [], "ref": REF[r["task_id"]], "c7": [], "q3": [], "q3first": [], "q35": []} for r in T})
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
    if "QWEN3_CODES = QWEN3_FIRST = first_answers(" in c:  # no repair rounds
        c = c[:c.index("def agreement(row):")] + ("" if STAGE == "b" else 'QWEN3_CODES = QWEN3_FIRST = first_answers("qwen3", QWEN3)\n')
    if 'QWEN35_CODES = first_answers("qwen35", QWEN35)' in c and STAGE == "a": break
    if "CHECKS = run_qwen(" in c: break
    if "def reasoning_agreement(row)" in c and STAGE == "b": break
    run(c)
if STAGE == "prep":
    with open(H / "coder_in.jsonl", "w") as f: n = sum(bool(f.write(json.dumps({"id": r["task_id"], "prompt": g["chat_coder"](r), "n": 40}) + "\n")) for r in g["TEST"])
    print(n, "practice tasks"); print(g["chat_coder"](g["TEST"][5])[-1]["content"])
if STAGE == "vote":
    key = lambda o: json.dumps(o, sort_keys=True); E = {r["task_id"]: {"prompt": r["prompt"], "answer": g["FINAL"][r["task_id"]][1] if "FINAL" in g else g["VOTED"][r["task_id"]][1], "ref": REF[r["task_id"]], "c7": g["CODER_CODES"][r["task_id"]], "q3": g["QWEN3_CODES"][r["task_id"]], "q3first": g["QWEN3_FIRST"][r["task_id"]], "q35": g["QWEN35_CODES"][r["task_id"]]} for r in g["TEST"]}
    put(E); num = lambda v: float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and abs(v) < 1e300 else [num(x) for x in v] if isinstance(v, list) else {k: num(x) for k, x in v.items()} if isinstance(v, dict) else v; kind = {t: p["kind"] for t, p in json.load(open(H / "targets350.json")).items()}
    ok = {t: key(num(x["answer"])) == key(num(x["ref"])) for t, x in E.items()}; print("vote right on", sum(ok.values()), "of", len(E), "practice tasks |", {k: f"{sum(ok[t] for t in E if kind[t] == k)}/{sum(kind[t] == k for t in E)}" for k in ("usual", "other")})
