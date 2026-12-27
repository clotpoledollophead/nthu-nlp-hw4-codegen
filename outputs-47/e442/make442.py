"""E442: Coder-7B's program forms for the exact descriptions after eight solved tasks of the collection that also have an exact description (E426 did this for the short ones). Solved tasks: the train/dev tasks in their exact wording with their reference
programs, and the other test tasks with an exact description with the program behind our own answer (E337); never the task itself, no reference answer of the test. Targets: the 344 exact test descriptions and the 128 labelled tasks in their exact wording
(mode "style"). names = no sentence, only name, parameters and calls (as in E430; the labelled tasks have it already). The same text for every task. ids raw|0|MODE|TASK. Usage: make442.py -> in_{header,page,middle,names}.jsonl. Generative AI usage: written with help from Claude."""
import importlib.util, json, os, sys
from collections import Counter
H42 = os.path.dirname(os.path.abspath(__file__)); O42 = os.path.dirname(H42); sys.argv = ["x"]
spec = importlib.util.spec_from_file_location("make430", f"{O42}/e430/make430.py"); N = importlib.util.module_from_spec(spec); spec.loader.exec_module(N); E = N.E; ROW, number = N.ROW, N.number
STYLE = json.load(open(f"{O42}/v89nb/cache/lab89.json"))["style"]; RAW42 = json.load(open(f"{O42}/e337/raw337.json")); EXACT = sorted((t for t in E.own if not E.own[t]), key=number)
text = {**{("style", t): E.clean_(r["prompt"]) for t, r in STYLE.items()}, **{("test", t): E.clean_(ROW[t]["prompt"]) for t in EXACT}}
short_ones = {k: E.CASES[k] for k in E.CASES}  # E430's cases stay for the names form
CASES = {("pool", t): (text["test", t], x[1].strip("\n")) for t, x in RAW42.items() if len(x[1]) < 1200}
CASES.update({("solved", t): (text["style", t], E.SOLVED[t]["code"].replace("\r\n", "\n").strip("\n")) for t in E.SOLVED if t in STYLE and len(E.SOLVED[t]["code"]) < 1200})
names = [{"id": f"raw|0|test|{t}", "prefix": N.names_form(t, N.by_name(t))} for t in EXACT]
E.CASES = CASES; E.BAG = {k: E.W26(E.line(ROW[k[1]], x[0])) for k, x in CASES.items()}
jobs = [("style", t) for t in sorted(STYLE, key=number)] + [("test", t) for t in EXACT]
STOP = {"header": ["\n# Python3 program", "\n# Driver", "\nif __name__", "\nprint("], "page": ["\n```"], "middle": ["\n# Driver", "\nif __name__", "\n# Python3 program", "\n```"]}; STOP["names"] = STOP["header"]
print(len(CASES), "solved tasks with an exact sentence:", dict(Counter(k[0] for k in CASES)), "| targets", dict(Counter(s for s, _ in jobs)), "| examples from", dict(Counter(k[0] for s, t in jobs for k in E.nearest(t, text[s, t]))))
for kind, f in (("header", E.header_form), ("page", E.page_form), ("middle", E.middle_form), ("names", None)):
    L = [{"id": f"raw|0|{s}|{t}", "prefix": f(t, text[s, t], E.nearest(t, text[s, t])), "stop": STOP[kind]} for s, t in jobs] if f else [{**r, "stop": STOP["names"]} for r in names]
    for r in L:
        s, t = r["id"].split("|")[2:]; n = r["prefix"].count(text[s, t]); assert n == 0 if kind == "names" else n >= 1, r["id"]
        if kind != "names": assert sum(k[1] == t for k in E.nearest(t, text[s, t])) == 0
    open(f"{H42}/in_{kind}.jsonl", "w").write("".join(json.dumps(x) + "\n" for x in L)); print("=====", kind, len(L), "prompts, longest", max(len(x["prefix"]) for x in L), "characters")
    if kind == "header": print(L[200]["prefix"][-1300:])
