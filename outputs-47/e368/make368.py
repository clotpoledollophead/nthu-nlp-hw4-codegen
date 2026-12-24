"""E368: plain completions of Coder-7B in the form of a tutorial page, without solved examples. The completions of step 8 follow eight solved tasks of this collection, so they show the habits of its authors; but many short descriptions read like exercises
of programming tutorials, and what the author meant (a constant, what comes back if nothing is found, an unusual definition) is the habit of such pages. Three general forms, the same text for every task, the description word for word as given:
  page   = an exercise page: "## Exercise", the description, the function's header, the calls, "## Solution" and the beginning of a Python block;
  header = a program file as tutorials show it: "# Python3 program for the following problem:", the description, "# Function to solve the problem" and the def line.
  recite = the exercise page with "## Explanation" before the solution, so that the model first writes down what such a page would say about the exercise and then the program (recitation-augmented language models, arXiv:2210.01296).
No site is named, no results of calls are shown. That different forms solve different tasks although no single form is better on average: Ghoshal et al., ACL 2026 SRW (12 prompt styles for small Qwen coder models). Usage: make368.py -> in_KIND.jsonl; make368.py finish KIND -> out_KIND.jsonl, the complete programs with their missing imports (ids MODE|TASK: orig = labelled tasks with their own sentences, short2 = the filtered practice set, test = short descriptions of the test). Written with Claude."""
import json, os, re, sys; ARG = sys.argv[1:]; sys.argv = ["x"]; HERE = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(HERE); os.chdir(f"{O7}/e240"); sys.path[:0] = [f"{O7}/e240", f"{O7}/e233", f"{O7}/e213", f"{O7}/e221", f"{O7}/e216"]
from prep240 import *
own = json.load(open(f"{O7}/v89nb/own89.json")); SHORT = json.load(open(f"{O7}/e308/short308.json")); KEPT = json.load(open(f"{O7}/e308/kept308_form.json"))
words_ = clean  # as in the notebook: without the web links that 20 labelled tasks have and no test task has (they would make the labelled result look better than the test)
number = lambda t: int(t.split("/")[1])
def calls_(row): return [g["shorten"](row["entry_point"] + re.sub(r",\s*\)$", ")", x), 150) for x in row["inputs"]][:4]
def page(row, text): return ("# Python exercises with solutions\n\n## Exercise\n\n" + text + f"\n\nFunction: `{sig(row)}`\n\nCalls:\n\n```python\n" + "".join(c + "\n" for c in calls_(row)) + "```\n\n## Solution\n\n```python\n")
def recite(row, text): return page(row, text).rsplit("## Solution", 1)[0] + "## Explanation\n\n"
def block(text): p = text.split("```python\n", 1); return p[1] if len(p) == 2 else ""
def header_(row, text): return "# Python3 program for the following problem:\n# " + text + "\n#\n" + "".join(f"# {c}\n" for c in calls_(row)) + f"\n# Function to solve the problem\ndef {sig(row)}:\n"
if __name__ == "__main__" and ARG[:1] == ["finish"]:
    sys.path.insert(0, f"{O7}/e241"); from imports241 import add_imports; n = k = 0
    with open(f"{HERE}/out_{ARG[1]}.jsonl", "w") as f:
        for r in map(json.loads, open(f"{HERE}/raw_{ARG[1]}.jsonl")):
            _, s, t = r["id"].split("|"); start = f"def {sig(ROW[t])}:\n" if ARG[1] == "header" else ""; P = [add_imports((start + (block(x) if ARG[1] == "recite" else x)).split("\n```")[0].strip("\n")) for x in r["texts"]]
            n += len(P); k += sum(f"def {ROW[t]['entry_point']}(" in p for p in P); f.write(json.dumps({"id": f"{s}|{t}", "texts": P}) + "\n")
    print(ARG[1], n, "programs,", k, "define the function")
elif __name__ == "__main__":
    lab = json.load(open(f"{O7}/v89nb/cache/lab89.json"))["orig"]
    jobs = [("orig", t, words_(ROW[t]["prompt"])) for t in sorted(lab, key=number)] + [("test", t, words_(ROW[t]["prompt"])) for t in sorted((t for t in own if own[t]), key=number)] + [("short2", t, SHORT[t]) for t in sorted(KEPT, key=number)]
    from collections import Counter; print(dict(Counter(s for s, _, _ in jobs)))
    for kind, f in (("page", page), ("header", header_), ("recite", recite)):
        L = [{"id": f"raw|{s}|{t}", "text": f(ROW[t], x)} for s, t, x in jobs]
        for (s, t, x), r in zip(jobs, L): assert s == "short2" or words_(ROW[t]["prompt"]) in r["text"], (s, t)
        open(f"{HERE}/in_{kind}.jsonl", "w").write("".join(json.dumps(x) + "\n" for x in L)); print("=====", kind, len(L), "prompts, longest", max(len(x["text"]) for x in L)); print(L[0]["text"]); print("-----"); print(L[140]["text"])
