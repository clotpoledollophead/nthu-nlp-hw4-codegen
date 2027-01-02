"""E464: does the sentence contain a word that is a slip for a similar word in the function name (or the other way round)?  One prompt for every task; the pilot rows only ask whether the models know the term of the training task 603.
Usage: make464.py -> in_slip.jsonl, in_know.jsonl, in_know7b.jsonl.  Generative AI usage: written with help from Claude."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(H)
ASK = """{sentence}

{header}

It is called like this:
{calls}

The sentence above was typed by a person and may contain a slip: a word that was mixed up with a similar one. The names in the function header come from the finished program and may be misspelt too. Do not write the program. Compare the sentence with the name of the function, word by word:

1. Is there a word in the sentence that looks or sounds like a word in the function name, but is not the same word?
2. If so, which of the two is meant? Take the one that is a real term for this kind of task and that fits the rest of the sentence and the calls.
3. If this word is a technical term, say in two or three sentences what it means and how it is worked out step by step.

A difference in spelling only, a plural, or an abbreviation is not a slip. Most sentences contain no slip.

End with exactly one line, one of these:
Slip: "word in the sentence" should be "right word"
Slip: none"""
short = lambda x, n=300: x if len(x) <= n else x[:n * 2 // 3] + " ... " + x[-n // 3:]
rows = []
for m, f in (("orig", "e452/tasks_orig.json"), ("test", "e452/tasks_test.json"), ("exact", "e457/tasks_test.json")):
    for t, d in json.load(open(f"{O}/{f}")).items():
        head = "Implement this Python function:"; a, _, b = d["prompt"].partition(head); rows.append({"id": f"{m}|{t}", "messages": [{"role": "user", "content": ASK.format(sentence=a.strip(), header=(head + b).strip(), calls="\n".join(short(c) for c in d["calls"]))}]})
json.dump({r["id"]: 1 for r in rows}, open(f"{H}/ids464.json", "w")); open(f"{H}/in_slip.jsonl", "w").write("".join(json.dumps(r) + "\n" for r in rows))
d = json.load(open(f"{O}/e452/tasks_orig.json"))["MBPP/603"]; right = d["prompt"].replace("lucid", "ludic").strip(); assert right != d["prompt"].strip(); calls = "\n".join(d["calls"]); end = "\n\nThe function is called like this:\n" + calls + "\n\nWrite the complete function in one Python code block. It has to work for every input."
know = [("plain", right + end), ("recall", right + "\n\nThe function is called like this:\n" + calls + "\n\nFirst recall what ludic numbers are and how they are worked out, step by step. Then write the complete function in one Python code block. It has to work for every input.")]
open(f"{H}/in_know.jsonl", "w").write("".join(json.dumps({"id": f"{n}|MBPP/603", "messages": [{"role": "user", "content": x}], "n": 8}) + "\n" for n, x in know)); open(f"{H}/in_know7b.jsonl", "w").write("".join(json.dumps({"id": f"{n}|MBPP/603", "messages": [{"role": "user", "content": x}]}) + "\n" for n, x in know))
from collections import Counter
print(len(rows), "prompts:", Counter(r["id"].split("|")[0] for r in rows), "| longest", max(len(r["messages"][0]["content"]) for r in rows)); print(next(r for r in rows if r["id"] == "orig|MBPP/603")["messages"][0]["content"][:420])
