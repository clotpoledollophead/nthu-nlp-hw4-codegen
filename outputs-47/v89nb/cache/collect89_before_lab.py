"""Runs nb89_src.py with the saved answers. Every prompt of the new steps is looked up by its exact text in the experiment files (same model, same settings), so an answer is only reused for the identical prompt; prompts without an
answer are written to todo/NAME.jsonl under the hash of their text; fill89.sh answers them with the notebook's own workers into store/NAME.jsonl. Results: reuse89/NAME_out.jsonl (the notebook reads them as its own answers), tmp89/submission.csv and the changed answers.
Usage: collect89.py [strict]    strict = stop if any answer is missing. Written with Claude."""
import hashlib, json, os, re, shutil, sys, time
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; R = O.parent; T = H / "tmp89c"; T.mkdir(exist_ok=True); J = lambda p: [json.loads(l) for l in open(p)] if Path(p).exists() else []
[f.unlink() for f in T.glob("*")]; [shutil.copyfile(f, T / f.name) for f in (O / "v88nb/reuse88").glob("*") if not f.name.startswith("picks")]; lm = json.load(open(O / "e247/split247lm.json"))
lab_ids = [json.loads(l)["task_id"] for n in ("train", "dev") for l in open(R / f"data/{n}.jsonl", encoding="utf-8-sig") if l.strip()]
(T / "wording_out.json").write_text(json.dumps({**{t: {"own": [lm["cut"]], "test": [0.0]} for t in lab_ids}, **{t: {"own": [v], "test": [0.0]} for t, v in lm["test"].items()}}) if not (H / "reuse89/wording_out.json").exists() else (H / "reuse89/wording_out.json").read_text())
flip = lambda p: {"a": p["b"], "b": p["a"], "both": p["neither"], "neither": p["both"]}  # E254's files say which result is wrong, the notebook which one is correct
SOURCES = {"choose": [("e268/choose_in", "e268/choose_q35", 0), ("e281/choose_in", "e281/choose_q35", 0)], "with_rules": [("e268/j_in_test", "e268/j268_test", 1), ("e281/j_in_test", "e281/j281_test", 1)],
           "without_rules": [("e280/j_in_test", "e280/free_test", 1), ("e281/j_in_test", "e281/j281_test", 1)], "plain_qwen35": [("e233/raw_test_own_in", "e233/raw_test_q35", 0)], "plain_qwen3": [("e233/raw_test_own_in", "e233/raw_test_q3", 0)],
           "think": [("e268/t_in", "e268/t_q35", 0)]}
KINDS = {"choose": "answers", "with_rules": "verdicts", "without_rules": "verdicts", "plain_qwen35": "plain", "plain_qwen3": "plain", "reverse": "reverse", "think": "think"}
text = lambda r: json.dumps(r["messages"]) if "messages" in r else r["prefix"] + "\0" + r.get("target", "")
mark = lambda r: hashlib.sha1(text(r).encode()).hexdigest()[:20]
def known(name):
    """{hash of the prompt: answer} from the experiment files and from the notebook's own workers."""
    D = {}
    for a, b, f in SOURCES.get(name, []):
        A = {r["id"]: r for r in J(O / f"{b}.jsonl")}
        for r in J(O / f"{a}.jsonl"):
            if r["id"] in A: x = A[r["id"]]; D.setdefault(mark(r), {k: ([flip(p) for p in x["p"]] if k == "p" and f else x[k]) for k in ("texts", "p", "ll", "cut") if k in x and not (name == "think" and k == "p")})
    for r in J(H / f"store/{name}.jsonl"): D[r["id"]] = {k: v for k, v in r.items() if k != "id"}
    return D
MISSING = {}
def collect(name, kind, prompts, model=None, n=2):
    form = {"plain": lambda x: {"prefix": x}, "reverse": lambda x: {"prefix": x[0], "target": x[1]}}.get(kind, lambda x: {"messages": x}); f = T / f"{name}_out.jsonl"
    old = {r["id"]: r for r in J(f)} if name == "plain" else {}; D = {} if old else known(name); out, todo = {}, {}
    for i, x in prompts.items():
        r = old.get(i) or D.get(mark(form(x)))
        if r: out[i] = {**r, "id": i}
        else: todo[mark(form(x))] = {"id": mark(form(x)), **form(x), **({"n": n} if kind == "think" else {})}; out[i] = {"id": i, "none": 1, "texts": [""] * (40 if kind == "plain" else 2), "p": [{"a": 0, "b": 0, "both": 0, "neither": 0}] * 2, "ll": 0.0, "cut": [False] * 2}
    bad = sum("none" in r for r in out.values()); print(f"{name}: {len(prompts) - bad} of {len(prompts)} answers known", flush=True); MISSING[name] = bad
    if not old: (H / f"reuse89/{name}_out.jsonl").write_text("".join(json.dumps(r) + "\n" for r in out.values() if "none" not in r))
    t = H / f"todo/{name}.jsonl"; t.write_text("".join(json.dumps(r) + "\n" for r in todo.values())) if todo else t.unlink(missing_ok=True)
    assert not (todo and "strict" in sys.argv), name; return out
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(R / "data"), HW4_OUTPUT_DIR=str(T), HF_HUB_OFFLINE="1", CUDA_VISIBLE_DEVICES=""); os.environ.pop("HW4_REUSE_DIR", None); g = {"__name__": "nb"}
C = H / "cache/typed.json"; TC = json.load(open(C)) if C.exists() else {}; n0 = len(TC); cells = [c for c in re.split(r"(?m)^# %%", (H / "nb89_src.py").read_text())[1:] if not c.startswith(" [markdown]")]; t0 = time.time()
def after(name, make):  # replace a function of the notebook as soon as it is defined
    global PATCH; PATCH.append((name, make))
PATCH = []; after("run_compare", lambda f: collect)
after("run_qwen", lambda f: lambda name, model, prompts, extra_context, required=True: collect(name, "think", {i: m for i, m, n in prompts}) if name == "think" else f(name, model, prompts, extra_context, required))
def cached(f):
    def python_form(row, code, i):
        k = f"{row['task_id']}|{i}|{code}"
        if k not in TC: TC[k] = f(row, code, i)
        return TC[k]
    return python_form
after("python_form", cached)
for i, c in enumerate(cells):
    parts = [c]
    for name, make in PATCH:  # split the cell behind the function, so that the replacement is in place when the rest of the cell runs
        new = []
        for p in parts:
            m = re.search(rf"(?ms)^def {name}\(.*?\n(?=\S)", p) if isinstance(p, str) else None
            new += [p[:m.end()], (name, make), p[m.end():]] if m else [p]
        parts = new
    for p in parts:
        if isinstance(p, tuple): g[p[0]] = p[1](g[p[0]])
        else: exec(compile(p, f"cell{i}", "exec"), g)
    if "def run_codes(" in c: g["executed"].update({(t, x): o for p in (O / "v85nb/cache").glob("*.jsonl") for t, x, o, *_ in J(p)})
    print(f"[cell {i} done, {time.time() - t0:.0f} s]", flush=True)
if len(TC) > n0: C.write_text(json.dumps(TC))
[shutil.copyfile(T / f"{w}_worker.py", H / f"store/{w}_worker.py") for w in ("compare", "qwen")]; print("missing:", {k: v for k, v in MISSING.items() if v}); key = g["answer_key"]; E = g["EVIDENCE"]; P = g["PAIRS"]
V85 = {r["task_id"]: json.loads(r["outputs"]) for r in __import__("csv").DictReader(open(O / "submission-v85.csv"))} if (O / "submission-v85.csv").exists() else {}
for t in g["changed"]:
    b = max((k for k in P if k.split("|")[0] == t), key=E.get); own = t in g["OWN_WORDING"]; new = key(P[b]["outputs"]); x = V85.get(t)
    print(f"{t[5:]:>4} {'own' if own else 'exact':5} {E[b]:+.2f} {'' if own or x is None else ('becomes V85' if new == key(x) else 'leaves V85' if key(g['FINAL'][t][1]) == key(x) else 'neither'):11}", "with", *(f"{g['verdict'](g['WITH_RULES'], b):+.2f}" if g["CHOSEN"][b] else "  -  ",), "| reverse", f"{g['REVERSE'][b]:+.2f}" if b in g.get("REVERSE", {}) else "-", "| first", f"{g['FIRST'][b]:+.2f}", "think", f"{g['picked'](b):+.2f}" if b in g["CLOSE"] else "-", "|", " ".join(f"{str(P[b]['old'][i])[:40]} -> {str(P[b]['new'][i])[:40]}" for i in list(P[b]["old"])[:1]))
json.dump({k: {"evidence": E[k], "new": P[k]["outputs"], "key": P[k]["key"]} for k in E}, open(H / "cache/evidence.json", "w"))
