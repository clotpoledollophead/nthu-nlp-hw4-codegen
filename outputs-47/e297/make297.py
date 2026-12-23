"""E297: several readings of one description (Qwen3.5-9B, thinking, 4 answers per task). Reason: where version 89 still fails on exact descriptions, all programs share one reading (143, 452, 838), and checking the finished program again repeats that reading
(E244 A: 142 of 174 tasks confirmed by all four checks). Papers: models often collapse onto one wrong reading and sampling more does not bring the others (arXiv:2607.01953); they can be asked for the different readings (arXiv:2508.14114).
So one answer has to give three readings that differ in the result of at least one call, with one program each. Every program only brings new results for the comparisons of step 9, never votes. The same text for every task.
Usage: make297.py -> in_test.jsonl (exact test descriptions whose programs disagree), in_lab.jsonl (the same for the labelled tasks in the test's style). split297.py turns the answers into one program per text. Written with Claude."""
import json, sys; sys.argv = ["x"]; sys.path[:0] = ["../e213", "../e221"]
from common213 import *
H = Path(__file__).resolve().parent; C = {m: json.load(open(O / f"v89nb/cache/comp_{m}_v.json")) for m in ("test", "style")}; own = json.load(open(O / "v89nb/own89.json")); S = json.load(open(O / "v89nb/cache/lab89.json"))
ASK = """The description is short, and careful readers could understand it in different ways and end up with functions that return different results for the calls above. Find the three most sensible readings:
- Go through every phrase: which argument is which and in what order they come, what counts as an item, what happens with an argument of an unusual kind, what is computed, and what exactly is returned (type, nesting, order).
- Every reading has to use every phrase of the description. A phrase that would change nothing is a sign that it means something else. Do not add demands that are not in the text.
- Any two readings must differ in the result of at least one of the calls. Put the most likely reading first.
For each reading write one line that starts with "Reading 1:", "Reading 2:" or "Reading 3:" and says how it understands the description, and directly after it the complete Python function `{entry}` for this reading in its own ```python block, with the imports it needs and without tests or examples."""
def chat(row): return [{"role": "user", "content": g["with_calls"](row) + "\n\n" + ASK.format(entry=row["entry_point"])}]
if __name__ == "__main__":
    ts = sorted({k.split("|")[0] for k in C["test"] if not own[k.split("|")[0]]}, key=lambda t: int(t[5:])); rows = [{"id": f"test|{t}", "n": 4, "answer": 2560, "messages": chat(ROW[t])} for t in ts]; (H / "in_test.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    lab = sorted({k.split("|")[0] for k in C["style"]}, key=lambda t: int(t[5:])); L = [{"id": f"style|{t}", "n": 4, "answer": 2560, "messages": chat(dict(ROW[t], prompt=S["style"][t]["prompt"]))} for t in lab]; (H / "in_lab.jsonl").write_text("".join(json.dumps(r) + "\n" for r in L))
    print(len(rows), "test tasks,", len(L), "labelled ones"); print(rows[0]["messages"][0]["content"])
