"""E452: other functions that a short description allows. Both reasoning models see the description, the calls, the program that most programs agree with and what it returns (our own answer, never a reference), and write up to four versions that fit the words but settle one open point in another way. Every result of such a version is only a possible new rival for the comparison.
The list of open points is general; every task gets the same text. ids MODE|TASK. Usage: make452.py -> in452.jsonl. Generative AI usage: written with help from Claude."""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(H)
BE = {"MBPP/" + t for t in re.search(r'BEHIND = \{"MBPP/" \+ t for t in "([\d ]+)"', open(f"{O}/e257/make257.py").read())[1].split()}; KEEP = set(json.load(open(f"{O}/e308/kept308_form.json"))) - {f"MBPP/{x}" for x in "143 159 452 857 838".split()}
ASK = """{prompt}

It is called like this:
{calls}

Most programs that are written for this description work like this one:

```python
{program}
```

They return:
{results}

Short descriptions leave some points open, and the author of an exercise sometimes had something else in mind than most readers. Write up to four other versions of the function that another careful author could have written for exactly these words. Every version has to fit the words of the description and the kind of arguments in the calls, but it settles one open point in another way, so that it returns something else for at least one of these calls. Points that short descriptions often leave open:
- what is returned: a number, a truth value, a text, one item or all of them, the items or their positions, a pair, a nested or a flat list;
- counting: from 0 or from 1, and whether the ends of a range belong to it;
- equal or repeated values: which one wins, whether they are kept or counted once;
- special cases: what is returned if nothing is found or if the input makes no sense;
- the order of the result: as in the input, sorted, largest first;
- numbers: whole-number or exact division, rounding, the value that is used for a constant;
- the meaning of a technical term, or of words such as "between", "first", "difference" or "consecutive".

Begin with the version that you find most likely. For each version write one line "Version N: ..." that says in a few words what it does in another way, then the complete program in a Python code block. The programs have to work for every input; never write the results of the calls above into a program."""
short = lambda x, n=300: x if len(x) <= n else x[:n * 2 // 3] + " ... " + x[-n // 3:]
if __name__ == "__main__":
    L = []
    for m in ("orig", "short2", "test"):
        for t, d in json.load(open(f"{H}/tasks_{m}.json")).items():
            if m == "orig" and t in BE or m == "short2" and t not in KEEP: continue
            text = ASK.format(prompt=d["prompt"].rstrip(), calls="\n".join(short(c) for c in d["calls"]), program=d["program"].strip(), results="\n".join(f"{short(c, 160)} -> {short(str(r), 240)}" for c, r in zip(d["calls"], d["results"])))
            L.append({"id": f"{m}|{t}", "messages": [{"role": "user", "content": text}], "n": 2})
    open(f"{H}/in452.jsonl", "w").write("".join(json.dumps(x) + "\n" for x in L)); print(len(L), "prompts:", {m: sum(x["id"].startswith(m + "|") for x in L) for m in ("orig", "short2", "test")}, "| longest", max(len(x["messages"][0]["content"]) for x in L)); print(L[60]["messages"][0]["content"][:1500])
