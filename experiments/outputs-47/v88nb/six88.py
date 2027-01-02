import sys; sys.argv = ["check88.py"]; import contextlib, io
with contextlib.redirect_stdout(io.StringIO()): exec(open("check88.py").read().split("ok = lambda name")[0], globals())
P = json.load(open(O / "e221/pool221.json")); REFJ = json.load(open(O / "e209/ref.json")); rows = {r["task_id"]: r for r in g["TRAIN"] + g["DEV"]}; key = g["answer_key"]
for t in sorted(set(rows) - set(P), key=lambda t: int(t[5:])):
    r = rows[t]; ref = g["collect_outputs"](r, r["code"]); print(t, "train" if r in g["TRAIN"] else "dev", "| in ref.json", t in REFJ, "| reference gives", json.dumps(ref)[:110], "| passes its own tests", g["passes_dev"](r, r["code"]), "| options", len(g["OPTIONS"].get(t, [])), "solved", t in g["SOLVED"], "|", r["test_list"][0][:110])
print("solved here but not in the experiments:", sorted(g["SOLVED"] - {t for t in json.load(open(O / "e221/kb.jsonl.options.json"))}))
