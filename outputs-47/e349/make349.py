"""E349: the idea of E348 for the short descriptions in the collection's own wording: "write the author's program down again". Of the 22 labelled short descriptions that version 92 gets wrong, 8 have no program with the right result at all, and no error is
left where all programs agree. A short sentence leaves the author's habits open; reasoning models fill the gaps with what they find sensible, not with what a beginner's textbook program does. So the prompt turns the task around: the author had a finished simple
program and described it afterwards in one short sentence.
Versions: a = only this text; b = the same text after the eight most similar solved train/dev tasks (the examples of step 8, never the task itself), which show the habits. The same text for every task, the description itself is unchanged.
MODE orig (85 labelled tasks whose programs disagree), test (146 short test descriptions), short2 (practice set, once it exists). -> in_MODE_a.jsonl, in_MODE_b.jsonl. Usage: make349.py MODE. Written with Claude."""
import json, sys; MODE349 = sys.argv[1]; sys.argv = ["x"]; sys.path[:0] = ["../e213", "../e221"]
from common213 import *
H = Path(__file__).resolve().parent; P = json.load(open(O / f"e340/programs_{'orig' if MODE349 == 'orig' else 'test'}.json"))
ASK = """This description comes from a collection of small Python exercises. Its author had a finished program at hand and described it afterwards in one short sentence, so details of the program are missing in the sentence. Write that program down again, as the author most probably wrote it.

Settle these points first, from the sentence, the name of the function, its parameters and the calls:
- What comes back at the end: one value, a list, a tuple, a text, or True and False? The function returns its result, it does not print it.
- Which simple textbook method would a beginner use for this task? Where the sentence leaves something open (equal items, counting from 0 or from 1, the last item, nothing found, an empty list), the result is whatever this simple method gives, not what would be most sensible.
- The calls are ordinary calls of the program. If an argument looks unusual, the program takes it as it is.

Then give the complete Python function `{entry}` in one ```python block with the imports it needs, without tests or examples. Keep it as short and direct as a program for beginners, and add no checks of your own."""
SHOW = "Here are some solved exercises of the same collection. They show how its authors understand their descriptions and what their programs return.\n\n```python\n{examples}\n```\n\nNow the next exercise.\n\n"
own = json.load(open(O / "v89nb/own89.json")); num = lambda t: int(t[5:])
if MODE349 == "orig": tasks = sorted({k.split("|")[0] for k in json.load(open(O / "v89nb/cache/comp_orig_n92.json"))}, key=num); rows = {t: ROW[t] for t in tasks}; before = {t: P[t]["prefix"] for t in tasks}
elif MODE349 == "test": tasks = sorted({k.split("|")[0] for k in json.load(open(O / "v89nb/cache/comp_test_n92.json")) if own[k.split("|")[0]]}, key=num); rows = {t: ROW[t] for t in tasks}; before = {t: P[t]["prefix"] for t in tasks}
else:
    kept = json.load(open(O / "e308/kept308.json")); S2 = {r["task_id"]: r for r in map(json.loads, open(O / "e308/data/test.jsonl"))}; tasks = sorted((t for t in kept if "short" in P[t]), key=num); rows = {t: dict(ROW[t], prompt=S2[t]["prompt"]) for t in tasks}; before = {t: P[t]["short"]["prefix"] for t in tasks}
def examples(prefix):
    """The solved tasks in front of the task's own header, without the first line."""
    text = prefix[:prefix.rindex("# Task:")].rstrip("\n"); return text.split("\n\n", 1)[1] if text.startswith("# Python functions") else text
for v in "ab":
    R = [{"id": f"{MODE349}|{t}", "n": 4, "messages": [{"role": "user", "content": (SHOW.format(examples=examples(before[t])) if v == "b" else "") + g["with_calls"](rows[t]) + "\n\n" + ASK.format(entry=rows[t]["entry_point"])}]} for t in tasks]
    twins = [(t, [e for e in re.findall(r"(?m)^# Task: (.*)$", examples(before[t])) if v == "b" and f"def {rows[t]['entry_point']}(" in examples(before[t]) and e.strip() == re.findall(r"(?m)^# Task: (.*)$", before[t])[-1].strip()]) for t in tasks]; assert not any(x for _, x in twins), twins  # a task is never its own example
    (H / f"in_{MODE349}_{v}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in R)); print(MODE349, v, len(R), "prompts, longest", max(len(r["messages"][0]["content"]) for r in R), "characters")
print(R[7]["messages"][0]["content"][-2600:])
