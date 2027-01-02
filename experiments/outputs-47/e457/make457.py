"""E457: other readings of the precise descriptions. Both reasoning models see the description, the calls, the program that most programs agree with and what it returns (our own answer, never a reference), check it phrase by phrase and write up to four versions that a careful reader could defend. Every result of such a version is only a possible new rival for the comparison. The list of points is general; every task gets the same text.
ids MODE|TASK. Usage: make457.py -> in457.jsonl. Generative AI usage: written with help from Claude."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
ASK = """{prompt}

It is called like this:
{calls}

Most programs that are written for this description work like this one:

```python
{program}
```

They return:
{results}

This description is meant to be precise, but the programs can still have missed or misread a part of it. Go through it phrase by phrase and compare every phrase with the results above. Then write up to four other versions of the function that a careful reader could defend with the words of the description. Each version reads one phrase more literally, or settles one point that the words leave open in another way, so that it returns something else for at least one of these calls. Points that are often missed or read in two ways:
- what is returned: a number, a truth value, a text (word for word as the description gives it), one item or all of them, the items or their positions, a pair, a set, a nested or a flat list;
- counting: from 0 or from 1, and whether the ends of a range belong to it;
- equal or repeated values: which one wins, whether they are kept or counted once;
- special cases that the description names, and what is returned there;
- the order of the result, and the order in which several steps are done;
- numbers: whole-number or exact division, rounding, the value that is used for a constant;
- which items a condition is about, and the meaning of a technical term or of words such as "between", "consecutive", "each" or "at most".

Begin with the version that you find most likely. For each version write one line "Version N: ..." that names the phrase and says how this version reads it, then the complete program in a Python code block. The programs have to work for every input; never write the results of the calls above into a program."""
short = lambda x, n=300: x if len(x) <= n else x[:n * 2 // 3] + " ... " + x[-n // 3:]
if __name__ == "__main__":
    L = []
    for m in ("style", "test"):
        for t, d in json.load(open(f"{H}/tasks_{m}.json")).items(): L.append({"id": f"{m}|{t}", "n": 2, "messages": [{"role": "user", "content": ASK.format(prompt=d["prompt"].rstrip(), calls="\n".join(short(c) for c in d["calls"]), program=d["program"].strip(), results="\n".join(f"{short(c, 160)} -> {short(str(r), 240)}" for c, r in zip(d["calls"], d["results"])))}]})
    open(f"{H}/in457.jsonl", "w").write("".join(json.dumps(x) + "\n" for x in L)); print(len(L), "prompts:", {m: sum(x["id"].startswith(m + "|") for x in L) for m in ("style", "test")}, "| longest", max(len(x["messages"][0]["content"]) for x in L)); print(L[200]["messages"][0]["content"][:900])
