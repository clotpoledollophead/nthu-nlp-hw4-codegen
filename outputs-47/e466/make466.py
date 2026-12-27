"""E466: Coder-7B's program forms (header, page, middle of step 9) after solved tasks that include the test descriptions which the organisers kept in the collection's own words.  Until now the solved tasks in front were the train/dev tasks and the
test tasks with an exact description (with a short sentence written by a model); the 256 kept sentences, the only other texts in the authors' own words, were never used.  Their program is the one behind version 101's answer (raw466.json), only if at least
half of the plain completions return this answer (219 tasks); no reference answer of the test, never the task itself.  A = the 12 most similar of train/dev + kept; B = the 16 most similar of all three sources.  The same text for every task.
ids raw|0|MODE|TASK.  Targets: all 256 kept test sentences, the labelled train/dev tasks with disputed results, the practice set.  Usage: make466.py -> in_{A,B}_{header,page,middle}.jsonl.  Generative AI usage: written with help from Claude."""
import importlib.util, json, os, sys
from collections import Counter
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(H); sys.argv = ["x"]
spec = importlib.util.spec_from_file_location("make426", f"{O}/e426/make426.py"); E = importlib.util.module_from_spec(spec); spec.loader.exec_module(E)
ROW, number = E.ROW, E.number; RAW = json.load(open(f"{H}/raw466.json")); KEPT = {t: x for t, x in RAW.items() if x[4] and x[3] >= .5 and len(x[1]) < 1200}
solved = {k: v for k, v in E.CASES.items() if k[0] == "solved"}; exact = {("pool", t): (E.CASES["pool", t][0], RAW[t][1].strip("\n")) for k, t in E.CASES if k == "pool" and t in RAW and not RAW[t][4] and len(RAW[t][1]) < 1200}
kept = {("kept", t): (E.clean_(ROW[t]["prompt"]), x[1].strip("\n")) for t, x in KEPT.items()}; SETS = {"A": ({**solved, **kept}, 12), "B": ({**solved, **kept, **exact}, 16)}
lab = json.load(open(f"{O}/v89nb/cache/lab89.json"))["orig"]; own = sorted((t for t, x in RAW.items() if x[4]), key=number)
jobs = [("orig", t, E.clean_(ROW[t]["prompt"])) for t in sorted(lab, key=number)] + [("test", t, E.clean_(ROW[t]["prompt"])) for t in own] + [("short2", t, E.SHORT[t]) for t in sorted(E.KEPT, key=number)]
STOP = {"header": ["\n# Python3 program", "\n# Driver", "\nif __name__", "\nprint("], "page": ["\n```"], "middle": ["\n# Driver", "\nif __name__", "\n# Python3 program", "\n```"]}; FORM = {"header": E.header_form, "page": E.page_form, "middle": E.middle_form}
print("targets", dict(Counter(s for s, _, _ in jobs)))
for name, (cases, n) in SETS.items():
    E.CASES = cases; E.BAG = {k: E.W26(E.line(ROW[k[1]], x[0])) for k, x in cases.items()}; near = {(s, t): E.nearest(t, x, n) for s, t, x in jobs}
    print(name, dict(Counter(k[0] for k in cases)), "| examples used", {m: dict(Counter(k[0] for (s, t), v in near.items() if s == m for k in v)) for m in ("orig", "test", "short2")})
    for kind in ("header", "page", "middle") if name == "A" else ("header", "page"):
        L = [{"id": f"raw|0|{s}|{t}", "prefix": FORM[kind](t, x, near[s, t]), "stop": STOP[kind]} for s, t, x in jobs]
        for (s, t, x), r in zip(jobs, L):
            assert all(k[1] != t for k in near[s, t]), (s, t); full = E.clean_(ROW[t]["prompt"]); assert s != "short2" or full == x or full not in r["prefix"], (s, t)
        open(f"{H}/in_{name}_{kind}.jsonl", "w").write("".join(json.dumps(r) + "\n" for r in L)); print("  ", kind, len(L), "prompts, longest", max(len(r["prefix"]) for r in L), "characters")
print(json.loads(open(f"{H}/in_A_header.jsonl").readlines()[100])["prefix"][-1500:])
