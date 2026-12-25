"""E428: programs of the two reasoning models for the short descriptions after they recall how a tutorial page solves the exercise. The six plain prompt forms of step 9 do this for Coder-7B; the reasoning models only got the task itself (steps 2 and 4).
No site is named, no results are shown, no test lines are asked for; the same text for every task. ids MODE|TASK as in E424. Usage: make428.py -> in428.jsonl (four programs each). Generative AI usage: written with help from Claude."""
import json, os, random, sys
sys.argv = ["x"]; H28 = os.path.dirname(os.path.abspath(__file__)); O28 = os.path.dirname(H28); sys.path.insert(0, f"{O28}/e424")
from make424 import ROW, SHORT, KEPT, own, clean_, number, g, TASK24
ASK28 = ("This task belongs to a collection of short exercises of the kind that programming tutorials solve on one page. The sentence is short, and the author's function already existed when it was written. First recall how such a tutorial usually solves this exercise: "
         "which steps its function takes and what it returns in the end (the value itself, its form, the order of the items, what comes back if nothing is found). If you know more than one usual solution, take the one that fits the function's name, its parameters and the calls best. "
         "Then write this function; where the sentence is open, keep to what the tutorial's function does.")
def prompt(t, text):
    row = dict(ROW[t]); mark = "\n\nImplement this Python function:"; assert row["prompt"].count(mark) == 1, t; row["prompt"] = text + mark + row["prompt"].split(mark)[1]
    return g["with_calls"](row) + "\n\n" + ASK28 + "\n\n" + TASK24.format(entry=row["entry_point"])
lab = json.load(open(f"{O28}/v89nb/cache/lab89.json"))["orig"]
jobs = [("orig", t, clean_(ROW[t]["prompt"])) for t in sorted(lab, key=number)] + [("test", t, clean_(ROW[t]["prompt"])) for t in sorted((t for t in own if own[t]), key=number)] + [("short2", t, SHORT[t]) for t in sorted(KEPT, key=number)]
L = [{"id": f"{s}|{t}", "n": 4, "messages": [{"role": "user", "content": prompt(t, x)}]} for s, t, x in jobs]; random.Random(428).shuffle(L)
open(f"{H28}/in428.jsonl", "w").write("".join(json.dumps(x) + "\n" for x in L)); print(len(L), "prompts, longest", max(len(x["messages"][0]["content"]) for x in L), "characters"); print(L[3]["messages"][0]["content"])
