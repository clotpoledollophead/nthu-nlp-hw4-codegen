"""E451: continuations of a file in the layout of the competition's own training file (one JSON object per line: "prompt", "entry_point", "code"), with solved tasks in the lines before. Fields that name the collection or hold expected results ("task_id", "source", "test_list", "test_imports") are left out.
  file  = the eight most similar solved tasks (as in E426: train/dev with their reference programs, exact test tasks with their short sentence and the program behind our own answer),
  calls = the same, with the calls of the task as one more field "inputs" before the code (as in the test file),
  train = eight random train/dev tasks only (five fixed sets).
Never the task itself, no reference answer of the test, one text for all tasks. ids raw|SET|MODE|TASK. Usage: make451.py -> in_NAME.jsonl. Generative AI usage: written with help from Claude."""
import importlib.util, json, os, re, sys
H51 = os.path.dirname(os.path.abspath(__file__)); O51 = os.path.dirname(H51)
spec = importlib.util.spec_from_file_location("make430", f"{O51}/e430/make430.py"); N = importlib.util.module_from_spec(spec); spec.loader.exec_module(N); E = N.E; ROW, CASES, number, sig = N.ROW, N.CASES, N.number, N.sig
def fields(row, text, calls):
    d = {"prompt": f"{text}\n\nImplement this Python function:\ndef {sig(row)}:\n", "entry_point": row["entry_point"]}
    if calls: d["inputs"] = E.calls_(row)
    return d
def line(k, calls): return json.dumps({**fields(ROW[k[1]], CASES[k][0], calls), "code": CASES[k][1] + "\n"}, ensure_ascii=False)
def ask(t, text, S, calls): return "".join(line(k, calls) + "\n" for k in S) + json.dumps(fields(ROW[t], text, calls), ensure_ascii=False)[:-1] + ', "code": "'
if __name__ == "__main__":
    lab = N.LAB30["orig"]; jobs = [("orig", t, E.clean_(ROW[t]["prompt"])) for t in sorted(lab, key=number)] + [("test", t, E.clean_(ROW[t]["prompt"])) for t in sorted((t for t in E.own if E.own[t]), key=number)] + [("short2", t, E.SHORT[t]) for t in sorted(E.KEPT, key=number)]
    OWN = sorted((k for k in CASES if k[0] == "solved"), key=lambda k: number(k[1])); print(len(CASES), "solved tasks,", len(OWN), "of them from train and dev"); L = {}
    L["file"] = [{"id": f"raw|0|{s}|{t}", "prefix": ask(t, x, E.nearest(t, x), False), "stop": ["\n"]} for s, t, x in jobs]
    L["calls"] = [{"id": f"raw|0|{s}|{t}", "prefix": ask(t, x, E.nearest(t, x), True), "stop": ["\n"]} for s, t, x in jobs]
    L["train"] = [{"id": f"raw|{j}|{s}|{t}", "prefix": ask(t, x, N.without(S, t, 8), False), "stop": ["\n"]} for j, S in enumerate(N.sets(OWN, 5, 8, 451)) for s, t, x in jobs]
    for name, rows in L.items():
        for r in rows:
            _, _, s, t = r["id"].split("|"); full = E.clean_(ROW[t]["prompt"]); p = r["prefix"]
            assert "mbpp" not in p.lower() and '"test_list":' not in p and '"source":' not in p and not re.search(r"assert \w+\(", p), r["id"]  # no name of the collection, no test lines with results
            if s == "short2" and full != E.SHORT[t]: assert json.dumps(full, ensure_ascii=False)[1:-1] not in p, r["id"]
        open(f"{H51}/in_{name}.jsonl", "w").write("".join(json.dumps(x) + "\n" for x in rows)); print(f"{name}: {len(rows)} prompts, longest {max(len(x['prefix']) for x in rows)} characters", flush=True)
    print(L["calls"][140]["prefix"][-1500:])
