"""E324: two more ways of looking at a task for Coder-7B (40 programs each): "nocalls" = the prompt of steps 2 and 4 without the example calls; "cpp" = first a C++ program, then its translation into Python. All earlier prompts show the calls
and ask for Python at once, so a misreading that comes from there is shared by all programs, like the misleading names of E315. Papers: Multi-Programming Language Ensemble (arXiv:2409.04114); mere rewording does not beat repeated sampling
(arXiv:2605.20473). The results are only new rivals for step 9, never votes. Usage: make324.py ask -> in_KIND.jsonl (ids MODE|TASK, disputed exact descriptions of the test and of the labelled set style); make324.py python RAW OUT -> only the
Python part of every answer. Written with Claude."""
import json, sys; ARGS = sys.argv[1:]; sys.argv = ["x"]; sys.path[:0] = ["../e213", "../e221"]
CPP = """Work in two steps.
1. Write this function in C++, the way an experienced C++ programmer would write it for this description.
2. Translate your C++ program statement by statement into the Python function `{entry}`. It gets its arguments as in the calls above and returns the same values as the C++ program.
Give the C++ program in one ```cpp block and the final Python code in one ```python block with the imports it needs and no tests or examples."""
def python_part(text): i = text.rfind("```python"); return text[i:] if i >= 0 else ""
if __name__ == "__main__" and ARGS[0] == "python":
    n = k = 0
    with open(ARGS[2], "w") as f:
        for r in map(json.loads, open(ARGS[1])): t = [python_part(x) for x in r["texts"]]; n += len(t); k += sum(map(bool, t)); f.write(json.dumps({**r, "texts": t}) + "\n")
    print(ARGS[1], n, "answers,", k, "with a Python part")
elif __name__ == "__main__":
    from common213 import *
    H = Path(__file__).resolve().parent; C = {m: json.load(open(O / f"v89nb/cache/comp_{m}_v.json")) for m in ("test", "style")}; own = json.load(open(O / "v89nb/own89.json")); S = json.load(open(O / "v89nb/cache/lab89.json")); task = g["QWEN3_TASK"]
    rows = [(f"test|{t}", ROW[t]) for t in sorted({k.split("|")[0] for k in C["test"] if not own[k.split("|")[0]]}, key=lambda t: int(t[5:]))] + [(f"style|{t}", dict(ROW[t], prompt=S["style"][t]["prompt"])) for t in sorted({k.split("|")[0] for k in C["style"]}, key=lambda t: int(t[5:]))]
    P = {"nocalls": lambda r: r["prompt"].rstrip("\n") + "\n\n" + task.format(entry=r["entry_point"]), "cpp": lambda r: g["with_calls"](r) + "\n\n" + CPP.format(entry=r["entry_point"])}
    for kind, f in P.items(): (H / f"in_{kind}.jsonl").write_text("".join(json.dumps({"id": i, "messages": [{"role": "user", "content": f(r)}]}) + "\n" for i, r in rows))
    print(len(rows), "tasks")
    for kind, f in P.items(): print("-----", kind); print(f(rows[0][1]))
