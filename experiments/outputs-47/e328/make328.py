"""E328: two more ways of looking at a task for Coder-7B (40 programs each), after neutral names (E315: 143, labelled 765) and C++ (E324: 143, labelled 769) had found right results that no earlier prompt gave.
"types" = first the kind of value that every call passes at every position and the words of the description that speak of it, then what is returned, then the function with full type annotations: C++ helps because every value needs a type there, and test
143 passes a list in one call and tuples in the others; "namescpp" = both methods that worked in one prompt: the header with neutral names (written by Qwen3.5-9B) and by way of C++. Only new rivals for step 9, never votes.
Usage: make328.py ask -> in_types.jsonl, in_namescpp.jsonl (ids MODE|TASK, the disputed exact descriptions of the test and of the labelled set style); make328.py names RAW OUT -> the Python part of every namescpp answer with the real function name.
Written with Claude."""
import json, re, sys; from pathlib import Path; MINE = sys.argv[1:]; sys.argv = ["x"]; HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent / "e315"), str(HERE.parent / "e324"), "../e213", "../e221"]
TYPES = """Work in three steps.
1. Look at every call above. For each argument position write down the type of the value in each call, with the types of the items inside it, and which words of the description speak of it. If the calls pass different kinds of values at the same position, the function has to treat every kind, and the description says how.
2. Write down in words what each call returns: the type, how many items, in which order.
3. Write the Python function `{entry}` with full type annotations (Union where the calls differ) that does exactly this.
Give the final code in one ```python block with the imports it needs and no tests or examples."""
if __name__ == "__main__":
    from make315 import *; from make324 import CPP, python_part
    if MINE[0] == "names":
        n = k = 0
        with open(HERE / MINE[2], "w") as f:
            for r in map(json.loads, open(HERE / MINE[1])):
                m, t = r["id"].split("|"); row, new = row_of(m, t), neutral_names(m, t); codes = [g["clean_code"](python_part(x), new) or "" if python_part(x) else "" for x in r["texts"]]; n += len(codes); k += sum(map(bool, codes))
                f.write(json.dumps({"id": r["id"], "texts": ["```python\n" + re.sub(r"\bsolve\b", row["entry_point"], c) + "\n```" if c else "" for c in codes]}) + "\n")
        print(n, "answers,", k, "programs")
    else:
        C = {m: json.load(open(O / f"v89nb/cache/comp_{m}_v.json")) for m in ("test", "style")}; T = [("test", t) for t in sorted({k.split("|")[0] for k in C["test"] if not own[k.split("|")[0]]}, key=lambda t: int(t[5:]))] + [("style", t) for t in sorted({k.split("|")[0] for k in C["style"]}, key=lambda t: int(t[5:]))]
        ask = lambda r, text: [{"role": "user", "content": g["with_calls"](r) + "\n\n" + text.format(entry=r["entry_point"])}]
        R = {"types": [(f"{m}|{t}", ask(row_of(m, t), TYPES)) for m, t in T], "namescpp": [(f"{m}|{t}", ask(neutral_names(m, t), CPP)) for m, t in T if t in NEW[m]]}
        for kind, rows in R.items(): (HERE / f"in_{kind}.jsonl").write_text("".join(json.dumps({"id": i, "messages": x}) + "\n" for i, x in rows)); print("-----", kind, len(rows), "tasks"); print(next(x for i, x in rows if i.endswith("/143"))[0]["content"])
