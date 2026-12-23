"""E251 (user's idea: one of the three models rewords the descriptions): rewording that is taught by the homework's own data. Every train/dev task has its short description and an exact version that Qwen3-8B wrote
with the author's solution at hand (E198). The rewording model reads such pairs and then writes the exact version of a new description without any solution. The same prompt for every task.
Examples per task: the pairs whose exact version turned a wrong vote into a right one ("telling", E251 pairs251.py) and the most similar other proven pairs, never the task itself.
Writes reword_lab.jsonl (128 labelled tasks, short wording, disputed ones first) and reword_own.jsonl (test tasks in the collection's own wording, disputed ones first). Usage: prep251.py. Written with Claude."""
import sys; sys.path[:0] = ["../e216", "../e213"]
from common216 import *
H1 = Path(__file__).resolve().parent; P1 = json.load(open(H1 / "pairs251.json"))
def tidy(d):
    d = re.sub(r"\s*https?://\S+|\s*geeksforgeeks\S+", "", " ".join(d.split("\n\nImplement")[0].split())); m = re.match(r"Write a function to (Write a |The function returns )", d)
    return d if not m else d[len("Write a function to "):] if m[1].startswith("Write") else "Write a function to return " + d[len("Write a function to The function returns "):]
def head(row): return row["prompt"].split("def ")[-1].split("\n")[0].strip().rstrip(":")
def calls_of(row, k=3): return "; ".join(g["shorten"](row["entry_point"] + re.sub(r",\s*\)$", ")", s), 130) for s in row["inputs"][:k])
def shown(row): return f"Short: {tidy(row['prompt'])}\nFunction: {head(row)}\nCalls: {calls_of(row)}"
def solved(row):  # an example: the calls with the author's results
    done = solved_calls(row, 3); return f"Short: {tidy(row['prompt'])}\nFunction: {head(row)}\n" + (f"The author's results: {'; '.join(done)}" if done else f"Calls: {calls_of(row)}")
INTRO = """The task descriptions of this collection were first written as short sentences. Such a sentence often leaves open, or even misstates, what exactly the function returns, and programs that follow it literally return something else than the author's own solution. Later the descriptions were rewritten into one exact sentence by someone who could see the author's solution. These examples show both versions and what the author's solution returned:

"""
ASK1 = """

Now write the exact version of the next description. You cannot see the author's solution. Judge from the examples, and from the results in them, what the authors of this collection usually mean by such a sentence: what is returned, in which form and order, and what happens in the special cases that occur in the calls. Keep everything that the short version says. Do not explain how to compute the result and do not mention the values of the calls. If the short version is already exact, repeat it unchanged.

{task}

End your answer with one line that starts with "Exact:" and contains only the sentence, beginning with "Write a function to"."""
def examples1(row, most=16):
    ids = [t for t in P1["telling"] if t != row["task_id"]]
    for e in g["similar_examples"](row, 200):
        if len(ids) >= most: break
        if e["task_id"] in P1["proven"] and e["task_id"] not in ids and e["task_id"] != row["task_id"]: ids.append(e["task_id"])
    return ids[::-1]  # the most similar pairs first, the telling ones last
def ask1(row): return [{"role": "user", "content": INTRO + "\n\n".join(f"{solved(ROW[t])}\nExact: {tidy(VAL[t]['prompt'])}" for t in examples1(row)) + ASK1.replace("{task}", shown(row))}]
if __name__ == "__main__":
    import schemes213 as V
    P = json.load(open(O / "e221/pool221.json")); many = lambda m: len({V.K(o) for n in ("c7", "q3first", "q35") for o in m[n] if o and not V.none(o)}) > 1
    lab = sorted(V.VAL, key=lambda t: (not many(P[t]), int(t[5:]))); lm = json.load(open(O / "e247/split247lm.json")); own = sorted(lm["own"], key=lambda t: (not many(V.TEST[t]), int(t[5:])))
    for name, ids, tag in (("lab", lab, "orig"), ("own", own, "test")):
        rows = [{"id": f"{tag}|{t}", "messages": ask1(ROW[t]), "n": 4} for t in ids]; (H1 / f"reword_{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows)); print(name, len(rows), "prompts, average characters", sum(len(r["messages"][0]["content"]) for r in rows) // len(rows), "| disputed", sum(many(P[t] if tag == "orig" else V.TEST[t]) for t in ids))
    if "show" in sys.argv: print(ask1(ROW["MBPP/750"])[0]["content"][:3800]); print("...\n" + ask1(ROW["MBPP/750"])[0]["content"][-1500:])
