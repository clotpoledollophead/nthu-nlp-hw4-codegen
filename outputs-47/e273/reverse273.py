"""E273: the reverse direction. The exact descriptions of the test were written by someone who saw the author's program, so the right program should explain the sentence best: for every result of a comparison pair the probability
of the given description is computed after each of its typical programs (codes273.json), with six solved examples (program, description) in front. No text is generated and nothing is trained.
  prompt: examples "Program: ... Description: ..." + the candidate program + "Description:"; score = sum of the log-probabilities of the description's tokens.
The examples are the train/dev tasks most similar to the description (never the task itself), in the same kind of wording: exact versions for the rewritten test half and the labelled "style" tasks, the original sentences for
the labelled "orig" tasks. The same layout for every task.
Usage: reverse273.py make -> rev_in.jsonl;   reverse273.py read rev_MODEL.jsonl[,..] OUT_PREFIX -> signal per pair (tanh of half the difference of the log-probabilities / SCALE). Written with Claude."""
import math, os, sys; ARGV = [os.path.abspath(a) if ".jsonl" in a and "," not in a else a for a in sys.argv[1:]]; CWD = os.getcwd(); sys.argv = [sys.argv[0], "none"]; HV = os.path.dirname(os.path.abspath(__file__)); H8V = os.path.join(HV, "../e268"); os.chdir(H8V); sys.path.insert(0, H8V)
from ask268 import *
from collections import defaultdict
sys.path.insert(0, HV); SCALE = float(os.environ.get("SCALE", "4"))
def text_of(row): return " ".join(re.sub(r"\s*https?://\S+|\s*geeksforgeeks\S+", "", row["prompt"].split("\n\nImplement")[0]).split())
def program(code):
    import ast
    tree = ast.parse(code)
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.Module)) and node.body and isinstance(node.body[0], ast.Expr) and isinstance(getattr(node.body[0], "value", None), ast.Constant) and isinstance(node.body[0].value.value, str): node.body = node.body[1:] or [ast.Pass()]
    return ast.unparse(tree)
def examples(row, w, most=6):
    ok = set(json.load(open(O / "e251/pairs251.json"))["proven"]); ids = []
    for e in g["similar_examples"](row, 200):
        t = e["task_id"]
        if t in ok and t != row["task_id"] and t not in ids and len(ROW[t]["code"]) < 900: ids.append(t)
        if len(ids) == most: break
    return "".join(f"Program:\n```python\n{program(ROW[t]['code'])}\n```\nDescription: {text_of(ROW[t] if w == 'orig' else VAL[t])}\n\n" for t in ids[::-1])
INTRO = "Programs of one collection, each followed by the sentence that says exactly what its function returns.\n\n"
if __name__ == "__main__" and ARGV[0] == "make":
    C, rows = json.load(open(f"{HV}/codes273.json")), []
    for wt, R in C.items():
        w, t = wt.split("|")
        if w == "test" and LM9["test"][t] >= LM9["cut"]: continue
        row = row_of(w, t); front = INTRO + examples(row, w)
        for i, (k, L) in enumerate(R.items()):
            for j, (c, n) in enumerate(L):
                if len(c) < 3000: rows.append({"id": f"{wt}|{i}|{j}", "key": k, "n": n, "prefix": front + f"Program:\n```python\n{c}\n```\nDescription:", "target": " " + text_of(row)})
    open(f"{HV}/rev_in.jsonl", "w").write("".join(json.dumps(r) + "\n" for r in rows)); print(len(rows), "programs,", dict(Counter(r["id"].split("|")[0] for r in rows)), "average characters", sum(len(r["prefix"]) for r in rows) // len(rows)); print(rows[0]["prefix"][-900:] + "<<" + rows[0]["target"] + ">>")
if __name__ == "__main__" and ARGV[0] == "read":
    sys.path.insert(0, f"{O}/e248"); os.chdir(f"{O}/e248"); from eval248 import V
    KEY = {r["id"]: r["key"] for r in map(json.loads, open(f"{HV}/rev_in.jsonl"))}; Z = []
    for p in ARGV[1].split(","):
        L = defaultdict(lambda: defaultdict(list))
        for r in map(json.loads, open(os.path.join(CWD, p))): w, t, *_ = r["id"].split("|"); L[f"{w}|{t}"][KEY[r["id"]]].append(r["ll"])
        Z.append({wt: {k: max(v) + math.log(sum(math.exp(x - max(v)) for x in v) / len(v)) for k, v in d.items()} for wt, d in L.items()})  # mean probability over the typical programs of a result
    json.dump(Z, open(f"{ARGV[2]}_ll.json", "w"))
    for part in ("test", "lab"):
        n = 0
        with open(f"{ARGV[2]}_{part}.jsonl", "w") as f:
            for k, p in P9.items():
                w, t, _ = k.split("|"); a, b = V.K(p["v87"]), V.K(p["other"]); d = [z[f"{w}|{t}"][b] - z[f"{w}|{t}"][a] for z in Z if a in z.get(f"{w}|{t}", {}) and b in z[f"{w}|{t}"]]
                if not d or (w == "test") != (part == "test"): continue
                s = math.tanh(sum(d) / len(d) / SCALE / 2); n += 1; f.write(json.dumps({"id": f"{k}|vo", "p": [{"a": (1 + s) / 2, "b": (1 - s) / 2, "both": 0, "neither": 0}]}) + "\n")
        print(part, n, "pairs")
