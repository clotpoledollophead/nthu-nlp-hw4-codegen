"""E426: the program forms of step 9 (header, page, middle) with eight solved tasks of the collection in front, written in the same form. The 7B knows the habits of the authors only when it continues code (E385), and those three forms so far show it no
solved task. Examples: the eight most similar ones of (a) the solved train/dev tasks with their reference programs and (b) the test tasks with an exact description, with their short sentence (E308) and the program behind our own answer (pool337.json);
no reference answers of the test, never the task itself, the most similar one last. The same text for every task. ids raw|MODE|TASK as in E368. Usage: make426.py -> in_{header,page,middle}.jsonl. Generative AI usage: written with help from Claude."""
import importlib.util, json, os, sys
sys.argv = ["x"]; H26 = os.path.dirname(os.path.abspath(__file__)); O26 = os.path.dirname(H26)
spec = importlib.util.spec_from_file_location("make368", f"{O26}/e368/make368.py"); M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
ROW, sig, clean_, calls_, number, SHORT, KEPT, own, SOLVED, RAW, g = M.ROW, M.sig, M.words_, M.calls_, M.number, M.SHORT, M.KEPT, M.own, M.SOLVED, M.RAW, M.g
POOL = json.load(open(f"{O26}/e337/pool337.json")); W26 = g["words"]; line = lambda row, text: text + " def " + sig(row)
near = lambda a, b: len(a & b) / max(len(a | b), 1); CASES = {("pool", t): (x[0], x[1].strip("\n")) for t, x in POOL.items() if len(x[1]) < 1200}
CASES.update({("solved", t): (clean_(RAW[t]["prompt"]), SOLVED[t]["code"].replace("\r\n", "\n").strip("\n")) for t in SOLVED if len(SOLVED[t]["code"]) < 1200}); BAG = {k: W26(line(ROW[k[1]], x[0])) for k, x in CASES.items()}
def nearest(t, text, n=8):
    target = W26(line(ROW[t], text)); return sorted((k for k in CASES if k[1] != t), key=lambda k: (-near(target, BAG[k]), number(k[1])))[:n][::-1]
def body(code):  # the lines after "def name(...):" if the program begins with it, else None
    first, _, rest = code.partition("\n"); return rest if first.startswith("def ") and first.rstrip().endswith(":") and rest.startswith((" ", "\t")) else None
def header_case(row, text, code): return "# Python3 program for the following problem:\n# " + text + "\n#\n" + "".join(f"# {c}\n" for c in calls_(row)) + "\n# Function to solve the problem\n" + code + "\n"
def page_head(row, text): return "## Exercise\n\n" + text + f"\n\nFunction: `{sig(row)}`\n\nCalls:\n\n```python\n" + "".join(c + "\n" for c in calls_(row)) + "```\n\n## Solution\n\n```python\n"
def drive(row): return "\n\n# Driver code\nif __name__ == \"__main__\":\n" + "".join(f"    print({c})\n" for c in calls_(row))
def header_form(t, text, S): return "\n\n".join(header_case(ROW[k[1]], *CASES[k]) for k in S) + "\n\n" + M.header_(ROW[t], text)
def page_form(t, text, S): return "# Python exercises with solutions\n\n" + "".join(page_head(ROW[k[1]], CASES[k][0]) + CASES[k][1] + "\n```\n\n" for k in S) + page_head(ROW[t], text)
def middle_form(t, text, S):
    files = [f"# Python3 program for the following problem:\n# {CASES[k][0]}\n\n# Function to solve the problem\n{CASES[k][1]}" + drive(ROW[k[1]]) for k in S]
    return "<|fim_prefix|>" + "\n\n".join(files + [f"# Python3 program for the following problem:\n# {text}\n\n# Function to solve the problem\ndef {sig(ROW[t])}:\n"]) + "<|fim_suffix|>" + drive(ROW[t]) + "<|fim_middle|>"
if __name__ == "__main__":
    lab = json.load(open(f"{O26}/v89nb/cache/lab89.json"))["orig"]
    jobs = [("orig", t, clean_(ROW[t]["prompt"])) for t in sorted(lab, key=number)] + [("test", t, clean_(ROW[t]["prompt"])) for t in sorted((t for t in own if own[t]), key=number)] + [("short2", t, SHORT[t]) for t in sorted(KEPT, key=number)]
    from collections import Counter; print(dict(Counter(s for s, _, _ in jobs)), "examples from", dict(Counter(k[0] for s, t, x in jobs for k in nearest(t, x))))
    STOP = {"header": ["\n# Python3 program", "\n# Driver", "\nif __name__", "\nprint("], "page": ["\n```"], "middle": ["\n# Driver", "\nif __name__", "\n# Python3 program", "\n```"]}
    for kind, f in (("header", header_form), ("page", page_form), ("middle", middle_form)):
        L = [{"id": f"raw|{s}|{t}", "prefix": f(t, x, nearest(t, x)), "stop": STOP[kind]} for s, t, x in jobs]
        for (s, t, x), r in zip(jobs, L): assert s != "short2" or clean_(ROW[t]["prompt"]) == x or clean_(ROW[t]["prompt"]) not in r["prefix"], (s, t)
        open(f"{H26}/in_{kind}.jsonl", "w").write("".join(json.dumps(x) + "\n" for x in L)); print("=====", kind, len(L), "prompts, longest", max(len(x["prefix"]) for x in L)); print(L[140]["prefix"][-1500:])
