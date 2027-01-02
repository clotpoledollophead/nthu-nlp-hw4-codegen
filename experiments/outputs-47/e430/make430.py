"""E430: other texts in front of Coder-7B's continuations (same tasks, same program forms as E426). The eight most similar solved tasks help the 7B to remember the author's program, but it sometimes just copies the form of a similar task. Here the solved tasks in front are
  rand_FORM = eight random solved tasks (five fixed sets per form, eight programs per set; FORM = header, page, middle), which cannot be copied so easily,
  quirk     = eight random ones of the solved tasks whose author's program does something else than our programs for the short sentence (five sets),
  near24    = the 24 most similar ones,      hundred = 100 random ones, the same for all tasks, like one long file,
  names     = no sentence at all: only name, parameters and calls, also in the eight solved tasks in front (the most similar ones by name and parameters).
Solved tasks as in E426: train/dev with their reference programs, test tasks with an exact description with the program behind our own answer; never the task itself, no reference answer of the test. One text for all tasks. ids raw|SET|MODE|TASK. Usage: make430.py -> in_NAME.jsonl.
Generative AI usage: written with help from Claude."""
import importlib.util, json, os, random, sys
H30 = os.path.dirname(os.path.abspath(__file__)); O30 = os.path.dirname(H30)
spec = importlib.util.spec_from_file_location("make426", f"{O30}/e426/make426.py"); E = importlib.util.module_from_spec(spec); spec.loader.exec_module(E)
ROW, CASES, W26, number, sig = E.ROW, E.CASES, E.W26, E.number, E.sig; LAB30 = json.load(open(f"{O30}/v89nb/cache/lab89.json"))
def result(v): return json.dumps(json.loads(v) if isinstance(v, str) else v, sort_keys=True) if v else None
from_same = lambda k: LAB30["short2" if k[0] == "pool" else "orig"].get(k[1])
QUIRK = sorted((k for k in CASES if (m := from_same(k)) and result(m["answer"]) != result(m["ref"]) and (k[0] == "solved" or k[1] in E.KEPT)), key=lambda k: number(k[1])); ALL = sorted(CASES, key=lambda k: (k[0], number(k[1])))
NAMES = {k: W26("def " + sig(ROW[k[1]])) for k in CASES}
def sets(pool, n, size, seed):  # n fixed sets, each with spare ones for the tasks that are in the set themselves
    R = random.Random(seed); return [R.sample(pool, size + 4) for _ in range(n)]
def without(S, t, size): return [k for k in S if k[1] != t][:size] if any(k[1] == t for k in S[:size]) else S[:size]
def by_name(t, n=8):
    target = W26("def " + sig(ROW[t])); return sorted((k for k in CASES if k[1] != t), key=lambda k: (-E.near(target, NAMES[k]), number(k[1])))[:n][::-1]
def bare(row): return "# Python3 program that is called like this:\n#\n" + "".join(f"# {c}\n" for c in E.calls_(row)) + "\n# Function to solve the problem\n"
def names_form(t, S): return "\n\n".join(bare(ROW[k[1]]) + CASES[k][1] + "\n" for k in S) + "\n\n" + bare(ROW[t]) + f"def {sig(ROW[t])}:\n"
if __name__ == "__main__":
    lab = LAB30["orig"]; jobs = [("orig", t, E.clean_(ROW[t]["prompt"])) for t in sorted(lab, key=number)] + [("test", t, E.clean_(ROW[t]["prompt"])) for t in sorted((t for t in E.own if E.own[t]), key=number)] + [("short2", t, E.SHORT[t]) for t in sorted(E.KEPT, key=number)]
    STOP = {"header": ["\n# Python3 program", "\n# Driver", "\nif __name__", "\nprint("], "page": ["\n```"], "middle": ["\n# Driver", "\nif __name__", "\n# Python3 program", "\n```"]}; FORM = {"header": E.header_form, "page": E.page_form, "middle": E.middle_form}
    print(len(CASES), "solved tasks,", len(QUIRK), "of them with another program than the short sentence suggests"); L = {}
    for i, form in enumerate(FORM): L[f"rand_{form}"] = [{"id": f"raw|{j}|{s}|{t}", "prefix": FORM[form](t, x, without(S, t, 8)), "stop": STOP[form]} for j, S in enumerate(sets(ALL, 5, 8, 430 + i)) for s, t, x in jobs]
    L["quirk"] = [{"id": f"raw|{j}|{s}|{t}", "prefix": E.header_form(t, x, without(S, t, 8)), "stop": STOP["header"]} for j, S in enumerate(sets(QUIRK, 5, 8, 440)) for s, t, x in jobs]
    L["near24"] = [{"id": f"raw|0|{s}|{t}", "prefix": E.header_form(t, x, E.nearest(t, x, 24)), "stop": STOP["header"]} for s, t, x in jobs]
    many = [k for k in ALL if len(CASES[k][1]) < 700]; H100 = random.Random(450).sample(many, 104); L["hundred"] = [{"id": f"raw|0|{s}|{t}", "prefix": E.header_form(t, x, without(H100, t, 100)), "stop": STOP["header"]} for s, t, x in jobs]
    L["names"] = [{"id": f"raw|0|{s}|{t}", "prefix": names_form(t, by_name(t)), "stop": STOP["header"]} for s, t, x in jobs]
    for name, rows in L.items():
        for r in rows:
            _, _, s, t = r["id"].split("|"); full = E.clean_(ROW[t]["prompt"])
            if s == "short2" and full != E.SHORT[t]: assert full not in r["prefix"], r["id"]
            if name == "names": assert full not in r["prefix"] and (s != "short2" or E.SHORT[t] not in r["prefix"]), r["id"]
        open(f"{H30}/in_{name}.jsonl", "w").write("".join(json.dumps(x) + "\n" for x in rows)); print(f"{name}: {len(rows)} prompts, longest {max(len(x['prefix']) for x in rows)} characters", flush=True)
    print(L["names"][140]["prefix"][-900:])
