"""Run a pipeline source with saved answers; prompts without a saved answer are generated on the visible GPU. Before the last step, a saved check is used only if it was made for
exactly this program and prompt: each SOURCE is DIR:WINNERS.json, a folder with check_out.jsonl and the winners those checks belong to. Also saves this run's winners.
Copy of v85nb/run85.py for V87 (uses the same store of program runs). Usage: run87.py SRC.py REUSE_DIR OUT_DIR WINNERS_OUT.json SOURCE [SOURCE ...]. Written with Claude."""
import json, os, re, sys
from pathlib import Path
src, reuse, out, win = (Path(x).resolve() for x in sys.argv[1:5]); H = Path(__file__).resolve().parent.parent / "v85nb"; R = H.parents[1]; out.mkdir(exist_ok=True); J = lambda p: [json.loads(l) for l in open(p)]
assert not any(out.glob("*.jsonl")), "the output folder must be new"
os.environ.update(HW4_SKIP_INSTALL="1", HW4_VLLM_PYTHON=str(R / ".venv-vllm/bin/python"), HW4_DATA_DIR=str(R / "data"), HW4_OUTPUT_DIR=str(out), HW4_REUSE_DIR=str(reuse), HF_HUB_OFFLINE="1")
sources = []
for x in sys.argv[5:]:
    d, w = x.rsplit(":", 1); C = {}
    for r in J(Path(d) / "check_out.jsonl"): C[r["id"]] = r
    sources.append((x, C, json.load(open(w))))
def saved_checks(g):
    prompt = {r["task_id"]: r["prompt"] for r in g["TASKS"]}; keep, used = [], {}
    for t, (code, _) in g["VOTED"].items():
        for name, C, W in sources:
            if t in W and not W[t]["searched"] and W[t]["code"] == code and W[t]["prompt"] == prompt[t] and all(f"{t}|{k}" in C for k in range(4)):
                keep += [C[f"{t}|{k}"] for k in range(4)]; used[name] = used.get(name, 0) + 1; break
    p = Path(g["OUTPUT_DIR"]) / "check_out.jsonl"; p.write_text("".join(json.dumps(r) + "\n" for r in keep)); print("saved checks that belong to this run's winners:", used, "| tasks without:", len(g["VOTED"]) - sum(used.values()))
CACHE = {}
if os.environ.get("EXEC_CACHE", "1") == "1":  # results of programs that were already run (cache85.py); the official notebook never uses this
    for p in (H / "cache").glob("*.jsonl"):
        for t, c, o, *_ in J(p): CACHE[t, c] = o
    print("cached program runs:", len(CACHE))
g = {"__name__": "nb"}
for c in re.split(r"(?m)^# %%", src.read_text())[1:]:
    if c.startswith(" [markdown]"): continue
    if "CHECKS = run_qwen(" in c:
        saved_checks(g)
        json.dump({t: {"code": v[0], "outputs": v[1], "searched": t in g.get("SEARCHED", {}), "agreed": t in g.get("agreed_tasks", []), "prompt": next(r["prompt"] for r in g["TASKS"] if r["task_id"] == t)} for t, v in g["VOTED"].items()}, open(win, "w"))
    exec(c.split("\n", 1)[1], g); sys.stdout.flush()
    if "executed = {}" in c: g["executed"].update(CACHE)
