"""E424: programs of the two reasoning models for the short descriptions, written after a look at solved tasks of the collection. The prompts of steps 2 and 4 show no example; here the six most similar test tasks with an exact description (their short sentence from
E308 and the program behind our own answer, pool337.json; no reference answers of the test) and the six most similar solved train/dev tasks stand in front, the most similar one last. Never the task itself; the same text for every task.
ids MODE|TASK (orig = labelled tasks with their own sentences, test = short descriptions, short2 = the filtered practice set). Usage: make424.py -> in424.jsonl (four programs each). Generative AI usage: written with help from Claude."""
import json, os, random, sys
sys.argv = ["x"]; H24 = os.path.dirname(os.path.abspath(__file__)); O24 = os.path.dirname(H24); sys.path.insert(0, f"{O24}/e426")
from make426 import ROW, sig, clean_, number, SHORT, KEPT, own, CASES, BAG, W26, line, near, g
TASK24 = g["QWEN3_TASK"]; FENCE24 = "`" * 3
INTRO = ("Below are solved tasks of one collection of Python functions. The sentences are short, and the authors do not always say everything in them: what comes back if nothing is found, the order and the form of the result, how a word is meant. "
         "The programs show how these authors mean their sentences.")
NEXT = "The next task of the same collection follows. Write the function that its author most probably had, for exactly these words. The solved tasks only show the authors' habits: the description of the task itself comes first."
def nearest(t, text, kind, n):
    target = W26(line(ROW[t], text)); return [(near(target, BAG[k]), k) for k in sorted((k for k in CASES if k[1] != t and k[0] == kind), key=lambda k: (-near(target, BAG[k]), number(k[1])))[:n]]
def prompt(t, text, original):
    S = [k for _, k in sorted(nearest(t, text, "pool", 6) + nearest(t, text, "solved", 6), key=lambda x: (x[0], x[1][0], -number(x[1][1])))]
    cases = "\n\n".join(f"Task: {CASES[k][0]}\n{FENCE24}python\n{CASES[k][1]}\n{FENCE24}" for k in S); row = dict(ROW[t]); mark = "\n\nImplement this Python function:"; assert row["prompt"].count(mark) == 1, t
    row["prompt"] = text + mark + row["prompt"].split(mark)[1]; return f"{INTRO}\n\n{cases}\n\n{NEXT}\n\n" + g["with_calls"](row) + "\n\n" + TASK24.format(entry=row["entry_point"])
if __name__ == "__main__":
    lab = json.load(open(f"{O24}/v89nb/cache/lab89.json"))["orig"]
    jobs = [("orig", t, clean_(ROW[t]["prompt"])) for t in sorted(lab, key=number)] + [("test", t, clean_(ROW[t]["prompt"])) for t in sorted((t for t in own if own[t]), key=number)] + [("short2", t, SHORT[t]) for t in sorted(KEPT, key=number)]
    L = [{"id": f"{s}|{t}", "n": 4, "messages": [{"role": "user", "content": prompt(t, x, clean_(ROW[t]["prompt"]))}]} for s, t, x in jobs]
    for (s, t, x), r in zip(jobs, L): c = r["messages"][0]["content"]; assert x in c and (s != "short2" or clean_(ROW[t]["prompt"]) == x or clean_(ROW[t]["prompt"]) not in c), (s, t)
    random.Random(424).shuffle(L); open(f"{H24}/in424.jsonl", "w").write("".join(json.dumps(x) + "\n" for x in L)); print(len(L), "prompts, longest", max(len(x["messages"][0]["content"]) for x in L), "characters"); print(next(x for x in L if x["id"].startswith("test"))["messages"][0]["content"][-1800:])
