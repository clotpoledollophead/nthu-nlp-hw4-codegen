"""E342, step 1: comparisons "right result against wrong result" for all tasks with different results (sets as in make340.py; at most 5 wrong results per task, the most frequent ones), and all comparisons of version 92 for the short test descriptions, in both
orders, as texts of the notebook (compare_text: description, the calls that tell the results apart, Result A, Result B). Adds one cell to version 92's source and runs it with the saved answers. -> pairs342_MODE.jsonl. Usage: pairs342.py MODE. Written with Claude."""
import json, os, subprocess, sys
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; MODE = sys.argv[1]; os.environ["TAG"] = "_n92"; sys.argv = ["x"]; sys.path.insert(0, str(O / "v89nb")); from score89 import V, C
K = lambda s: V.K(json.loads(s)); META = json.load(open(H / "meta340.json")); P = json.load(open(H / f"programs_{MODE}.json")); W = {}
for t, p in P.items():
    g = f"{MODE}|{t}"
    if g not in META: continue
    if MODE == "test" and p["own"]: W[t] = {"kind": "apply", "pairs": [[k, c["old"], c["new"]] for k, c in C["test"].items() if k.split("|")[0] == t]}; continue
    n = {}
    for key, src in p["results"].items(): n.setdefault(K(key), [0, key]); n[K(key)][0] += sum(sum(f.values()) for f in src.values())
    r = META[g]["ref"] or META[g]["final"]
    if r in n and len(n) > 1: W[t] = {"kind": "train", "pairs": [[f"{t}|{i}", n[r][1], n[k][1]] for i, k in enumerate([k for k in sorted(n, key=lambda k: -n[k][0]) if k != r and k in META[g]["results"]][:5])]}
(H / f"want342_{MODE}.json").write_text(json.dumps(W)); print(MODE, len(W), "tasks,", sum(len(w["pairs"]) for w in W.values()), "pairs", flush=True); src = O / f"v89nb/cache/nb92_src_pairs_{MODE}.py"
src.write_text((O / "v92nb/nb92_src.py").read_text().rstrip("\n") + f'''

# %%
WANT = json.load(open({str(H / f"want342_{MODE}.json")!r}))
SHORT_ROWS = {{row["task_id"]: row for row in read_jsonl({str(O / "e308/data/test.jsonl")!r})}} if {MODE!r} == "test" else {{}}
with open({str(H / f"pairs342_{MODE}.jsonl")!r}, "w") as file:
    for row in TEST:
        want = WANT.get(row["task_id"])
        if not want:
            continue
        programs = rivals(row)[1]
        for name, a, b in want["pairs"]:
            if a not in programs or b not in programs:
                continue
            pair = make_pair(row, (json.loads(a), programs[a]), (json.loads(b), programs[b]))
            if not comparable({{name: pair}}):
                continue
            rows = [({MODE!r}, row)] + ([("tshort", dict(row, prompt=SHORT_ROWS[row["task_id"]]["prompt"]))] if want["kind"] == "train" and row["task_id"] in SHORT_ROWS else [])
            for group, shown in rows:
                for order in ORDERS2:
                    file.write(json.dumps({{"id": f"{{group}}|{{name}}|{{order}}", "kind": want["kind"], "text": compare_head(dict(pair, row=shown), order, [])}}) + "\\n")
''')
subprocess.run([sys.executable, "-W", "ignore", "collect89.py", MODE, "strict"], cwd=O / "v89nb", check=True, env=dict(os.environ, TAG="_p42", SRC=str(src.relative_to(O / "v89nb")), OPENBLAS_NUM_THREADS="1", CUDA_VISIBLE_DEVICES=""), stdout=open(H / f"pairs_{MODE}.log", "w"), stderr=subprocess.STDOUT)
L_ = [json.loads(l) for l in open(H / f"pairs342_{MODE}.jsonl")]; print(MODE, len(L_), "texts;", {s: sum(r["id"].startswith(s + "|") for r in L_) for s in ("orig", "style", "test", "tshort")}, "mean characters", sum(len(r["text"]) for r in L_) // max(1, len(L_)))
