"""E459: a neutral description of both programs for the judge. "write": Qwen3.5-9B sees two programs (without comments), the calls and both results, but NOT the description of the task, and says in one or two sentences what each program returns, above all where they differ. "judge": the quick comparison of step 9, word for word, with these two texts between the results and the question.
One text for all tasks. Usage: make459.py write -> in_write.jsonl (kind "answers"); make459.py judge -> in_judge.jsonl (kind "verdicts", used by both judges). ids MODE|TASK|NUMBER|ORDER or ...|SAMPLE. Generative AI usage: written with help from Claude."""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(H); sys.path.insert(0, f"{O}/e453"); import make453 as M
WRITE = """Two Python functions are called in the same way but return different results.

Function A:
```python
{a}
```

Function B:
```python
{b}
```

{shown}

Tell somebody who cannot see the code what each function returns. Describe what the code does, not what its name says. Use one or two plain sentences for each function, and be exact about the point on which the two differ (which items count, whether both ends belong to it, what happens with equal items, with an empty input or when nothing is found, the order and the kind of the result). Do not say which function is better.

Answer in exactly this form:
A: ...
B: ..."""
KNOWN = """Somebody who saw only the code of the two programs, not the description, wrote down what they do:

The program behind Result A: {a}

The program behind Result B: {b}

Nobody has checked whether one of them fits the description; that is your task."""
def pairs():
    P = {f"{m}|{k}": d for m in ("orig", "short2", "test") for part in ("first", "new") if os.path.exists(f"{H}/pairs_{m}_{part}.json") for k, d in json.load(open(f"{H}/pairs_{m}_{part}.json")).items()}
    for i, d in M.heads():
        p = P.get(i)
        if p and p["new"] == d["new"] and p["old"] == d["old"]: yield i, d, p
def split(text):
    m = re.search(r"(?ms)^\W*(?:Function\s+)?A\W{0,4}:\s*(.+?)\n\s*\W*(?:Function\s+)?B\W{0,4}:\s*(.+)", text); clean = lambda x: re.sub(r"^[*\s]+|[*`#\s]+$", "", " ".join(x.split()))[:900]
    return (clean(m[1]), clean(m[2])) if m else None
if __name__ == "__main__":
    L, lost = [], 0
    if sys.argv[1] == "write":
        for i, d, p in pairs():
            for o in d["heads"]:
                a, b = (p["code_old"], p["code_new"]) if o == "old first" else (p["code_new"], p["code_old"]); shown = p["shown"][o].replace("Result A:", "Function A returns:").replace("Result B:", "Function B returns:"); L.append({"id": f"{i}|{o}", "messages": [{"role": "user", "content": WRITE.format(a=a[:3000], b=b[:3000], shown=shown)}]})
        out = f"{H}/in_write.jsonl"
    else:
        S = {r["id"]: r["texts"] for r in map(json.loads, open(f"{H}/out_write.jsonl"))}
        for i, d, p in pairs():
            for o in d["heads"]:
                for n, text in enumerate(S.get(f"{i}|{o}", ())[:1]):  # the first of two descriptions (time, 12-27 11:22)
                    x = split(text)
                    if not x: lost += 1; continue
                    L.append({"id": f"{i}|{o}|{n}", "messages": [{"role": "user", "content": "\n\n".join([d["heads"][o], KNOWN.format(a=x[0], b=x[1]), M.COMPARE.format(open=M.OPEN_WITH_RULES if d["rules"] else M.OPEN_POINTS)])}]})
        out = f"{H}/in_judge.jsonl"
    open(out, "w").write("".join(json.dumps(x) + "\n" for x in L)); print(out, len(L), "prompts | not in the asked form:", lost, "| longest", max(len(x["messages"][0]["content"]) for x in L)); print(L[len(L) // 3]["messages"][0]["content"])
