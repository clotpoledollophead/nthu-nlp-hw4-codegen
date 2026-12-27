"""E463, side question (train / dev only): after the function Coder-7B often goes on with calls of its own.  How often are these the calls that the task gives, and is the program in front of them right more often?  Only inputs are compared, never results.
Usage: echo463.py.  Generative AI usage: written with help from Claude."""
import ast, json, os, re, sys
from collections import Counter, defaultdict
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(H); sys.path.insert(0, H)
R = {r["task_id"]: r for f in ("train", "dev") for r in map(json.loads, open(f"{O}/../data/{f}.jsonl"))}
def calls(text, name):
    """The argument texts of all calls of the function that can be read, in a normal form."""
    out = set()
    for m in re.finditer(rf"\b{re.escape(name)}\s*\(", text):
        d, i = 1, m.end()
        while i < len(text) and d: d += (text[i] in "([{") - (text[i] in ")]}"); i += 1
        try: node = ast.parse(f"f({text[m.end():i - 1]})", mode="eval").body; out.add(repr([ast.literal_eval(a) for a in node.args]))
        except Exception: pass
    return out
GIVEN = {t: {c for line in r["test_list"] for c in calls(line, r["entry_point"])} for t, r in R.items()}
for form, f in (("header", "e368/raw_header"), ("page", "e368/raw_page"), ("recite", "e368/raw_recite"), ("middle", "e370/raw_middle"), ("cpp", "e370/raw_cpp")):
    n = own = hit = 0; tasks = Counter()
    for r in map(json.loads, open(f"{O}/{f}.jsonl")):
        m, t = r["id"].split("|")[-2:]
        if m != "orig" or t not in R: continue
        for x in r["texts"]:
            c = calls(x, R[t]["entry_point"]); n += 1; own += bool(c); k = len(c & GIVEN[t]); hit += k > 0; tasks[t] += k > 0
    print(f"{form:7} {n} texts, with calls of their own {own / n:.0%}, with at least one given call {hit / n:.1%}, tasks with such texts {sum(v > 0 for v in tasks.values())}, most: {tasks.most_common(6)}")
