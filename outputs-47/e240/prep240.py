"""E240: other forms of the plain completion of E233 (P1: 8 similar solved tasks as "# Task / # Function / # Call" comments + the author's code), for the 7B:
  P1 = the same prompts with another random seed (how much do 40 new samples change?),
  P2 = docstring form: signature, docstring with the description and the calls, then the author's body; the new task ends after its docstring,
  PM = many examples: all solved tasks of the other half (labelled tasks) or all solved tasks (affected and test tasks) in the form of P1, then the 8 most similar ones again.
The same text for every task; a labelled task never sees its own solution. Usage: prep240.py [test KIND]. Written with Claude."""
import sys; sys.path.insert(0, "../e233"); from prep233 import *
import ast, random
half = {t: i % 2 for i, t in enumerate(random.Random(240).sample(sorted({r["task_id"] for f in ("train", "dev") for r in map(json.loads, open(R / f"data/{f}.jsonl", encoding="utf-8-sig"))}, key=lambda t: int(t[5:])), 134))}; SOLVED = {r["task_id"]: r for r in g["TRAIN"] + g["DEV"]}
def sig(row): return row["prompt"].split("def ")[-1].split("\n")[0].strip().rstrip(":").strip()
def calls(row): return [g["shorten"](row["entry_point"] + (x[:-2] + ")" if x.endswith(",)") else x), 150) for x in row["inputs"]][:4]
def doc(row, text): return f"def {sig(row)}:\n    \"\"\"{text}\n\n" + "".join(f"    >>> {c}\n" for c in calls(row)) + "    \"\"\"\n"
def body(code, name):
    """The author's program with the docstring header in the place of its own def line; None if the function is not a plain top-level def."""
    try: T = ast.parse(code)
    except SyntaxError: return None
    f = [n for n in T.body if isinstance(n, ast.FunctionDef) and n.name == name]
    if len(f) != 1: return None
    pre = [n for n in T.body if n is not f[0]]; return "\n".join(ast.unparse(n) for n in pre), "\n".join("    " + l for n in f[0].body for l in ast.unparse(n).split("\n"))
def similar(row, k, ok): return [e for e in g["similar_examples"](row, 60) if ok(e)][:k][::-1]
def p2(row, k=8):
    parts = []
    for e in similar(row, k, lambda e: len(e["code"]) < 1200 and body(e["code"], e["entry_point"])): pre, b = body(e["code"], e["entry_point"]); parts.append((pre + "\n\n" if pre else "") + doc(ROW[e["task_id"]], clean(RAW[e["task_id"]]["prompt"])) + b)
    return "# Python functions of one collection. Every function does exactly what its docstring says.\n\n" + "\n\n\n".join(parts) + "\n\n\n" + doc(row, clean(row["prompt"]))
one = lambda t: header(ROW[t], clean(RAW[t]["prompt"])) + SOLVED[t]["code"].replace("\r\n", "\n").strip("\n") + "\n"
MANY = {h: "# Python functions of one collection. Every function does exactly what its task says.\n\n" + "\n\n".join(one(t) for t in random.Random(5).sample(sorted(SOLVED, key=lambda t: int(t[5:])), len(SOLVED)) if len(SOLVED[t]["code"]) < 700 and (h is None or half[t] != h)) for h in (0, 1, None)}
def pm(row, h): return MANY[h] + "\n\n" + "\n\n".join(one(e["task_id"]) for e in similar(row, 8, lambda e: len(e["code"]) < 1200)) + "\n\n" + header(row, clean(row["prompt"]))
if __name__ == "__main__":
    P221 = json.load(open("../e221/pool221.json")); a = sys.argv[1:]
    if a[:1] == ["test"]: jobs = [("test", t, ROW[t]) for t in V.TEST]; kinds = a[1:]
    else: jobs = [("orig", t, ROW[t]) for t in P221] + [("style", t, VAL[t]) for t in V.VAL] + [("known", t, ROW[t]) for t in KNOWN]; kinds = ["P1", "P2", "PM"]
    make = {"P1": lambda s, r: prompt233(r), "P2": lambda s, r: p2(r), "PM": lambda s, r: pm(r, half[r["task_id"]] if s in ("orig", "style") else None)}; from transformers import AutoTokenizer; tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Coder-7B-Instruct")
    for k in kinds:
        L = [{"id": f"raw|{s}|{t}", "text": make[k](s, r)} for s, t, r in jobs]
        for (s, t, r), x in zip(jobs, L):
            if s in ("orig", "style"): assert clean(RAW[t]["prompt"]) not in x["text"].rsplit("# Task:" if k != "P2" else "def ", 1)[0], (k, t)
        name = f"{k}_test_in.jsonl" if a[:1] == ["test"] else f"{k}_in.jsonl"; Path(name).write_text("".join(json.dumps(x) + "\n" for x in L)); n = [len(tok(x["text"])["input_ids"]) for x in L[::9]]; print(name, len(L), "prompts, tokens: median", sorted(n)[len(n) // 2], "longest", max(n))
    if a[:1] != ["test"]: print(p2(jobs[0][2])[-1500:])
