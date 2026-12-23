"""Runs the code cells of nb88_src.py with the saved answers (reuse88/) and compares prompts, options, imports and answers with the experiment files. Usage: check88.py [full]: without "full" it stops
before the plain completions and letters are read. Written with Claude."""
import json, os, re, shutil, sys, time
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; R = O.parent; T = H / "tmp"; T.mkdir(exist_ok=True); FULL = "full" in sys.argv; J = lambda p: [json.loads(l) for l in open(p)]
[f.unlink() for f in T.glob("*")]; [shutil.copyfile(f, T / f.name) for f in (H / "reuse88").glob("*.jsonl")]
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(R / "data"), HW4_OUTPUT_DIR=str(T), HF_HUB_OFFLINE="1", CUDA_VISIBLE_DEVICES=""); os.environ.pop("HW4_REUSE_DIR", None); g = {"__name__": "nb"}
cells = [c for c in re.split(r"(?m)^# %%", (H / "nb88_src.py").read_text())[1:] if not c.startswith(" [markdown]")]; t0 = time.time()
for i, c in enumerate(cells):
    part = c if FULL or "PLAIN = run_quick(" not in c else c[:c.index("PLAIN = run_quick(")]
    if "WEIGHTS = [" in c and not FULL: break
    exec(compile(part, f"cell{i}", "exec"), g); print(f"[cell {i} done, {time.time() - t0:.0f} s]", flush=True)
    if "def run_codes(" in c: g["executed"].update({(t, x): o for p in (O / "v85nb/cache").glob("*.jsonl") for t, x, o, *_ in J(p)}); print("results known before:", len(g["executed"]))
ok = lambda name, good, more="": print(("OK   " if good else "WRONG"), name, more)
TQ = json.load(open(O / "e214/tb.jsonl.options.json")); LAB = json.load(open(O / "e221/kb.jsonl.options.json")); key = g["answer_key"]; same = lambda a, b: [key(x) for x in a] == [key(x) for x in b]
OPT = g["OPTIONS"]; test = {r["task_id"] for r in g["DISPUTED"]}; lab = {t for t in OPT if t in g["LABELLED"]}
ok("disputed test tasks", test == set(TQ), f"{len(test)} {len(TQ)} only here {sorted(test - set(TQ))[:5]} only there {sorted(set(TQ) - test)[:5]}"); bad = [t for t in test & set(TQ) if not same(OPT[t], TQ[t]["options"])]; ok("their options and order", not bad, bad[:8])
ok("disputed labelled tasks", lab == set(LAB), f"{len(lab)} {len(LAB)} {sorted(lab ^ set(LAB))[:6]}"); bad = [t for t in lab & set(LAB) if not same(OPT[t], LAB[t]["options"])]; ok("their options and order", not bad, bad[:8])
want = {x["id"].split("|", 3)[3]: x for x in map(json.loads, open(O / "e231/MS_test_in.jsonl"))}; mine = {k: p for r in g["DISPUTED"] for k, p in g["pick_prompts"](r).items()}; bad = [k for k in want if mine.get(k) != want[k]["text"]]; ok(f"{len(want)} choice prompts", not bad and len(mine) == len(want), bad[:5])
if bad:
    a, b = mine.get(bad[0], ""), want[bad[0]]["text"]; i = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b))); print("first difference at", i, repr(a[i - 80:i + 120]), "\n  wanted", repr(b[i - 80:i + 120]))
ok("orders of the options", all(g["ORDERS"][k] == x["order"] for k, x in want.items()))
want = {x["id"].split("|")[-1]: x["text"] for x in J(O / "e233/raw_test_in.jsonl")}; bad = [r["task_id"] for r in g["TEST"] if g["plain_prompt"](r) != want[r["task_id"]]]; ok(f"{len(want)} plain prompts", not bad, bad[:5])
sys.path.insert(0, str(O / "e241")); from imports241 import add_imports; L = [re.split(r"\n(?:# (?:Task|Function|Call):|```)", x)[0].strip("\n") for r in J(O / "e233/raw_7b.jsonl")[::3] for x in r["texts"]]; bad = [c for c in L if add_imports(c) != g["add_imports"](c)]; ok(f"import repair on {len(L)} programs ({sum(add_imports(c) != c for c in L)} changed)", not bad, bad[:1])
if FULL:
    import csv; csv.field_size_limit(10**9); rd = lambda p: {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(p))}
    for name, a, b in (("V87's file", T / "submission_v87.csv", O / "submission-v87.csv"), ("V88 built from the experiment pool", T / "submission.csv", O / "v88/submission-v88-pool.csv")): x, y = rd(a), rd(b); d = [t for t in y if key(x[t]) != key(y[t])]; ok(name, not d and list(x) == list(y), f"different: {d[:10]}")
