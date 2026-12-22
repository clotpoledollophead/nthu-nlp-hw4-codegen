"""V78 evidence, part 2 (no test labels). Written with Claude."""
import ast, csv, json, re, sys
from collections import Counter
sys.path[:0] = [".", ".."]
J = lambda p: [json.loads(l) for l in open(p, encoding="utf-8-sig") if l.strip()]
D = lambda r: r["prompt"].split("\n\nImplement")[0].replace("\n", " ")
test = J("../../data/test.jsonl"); solved = [r for f in ("train", "dev") for r in J(f"../../data/{f}.jsonl")]
P = json.load(open("../v76/pool_test.json")); T = {r["task_id"]: r for r in test}
print("=== candidates by model")
for t in ("MBPP/22", "MBPP/159", "MBPP/387", "MBPP/950"):
    for s, n in (("c7", "7B"), ("q3", "Qwen3-8B"), ("q35", "Qwen3.5-9B")):
        print(t, n, Counter(k[:80] for k, b, c in P[t].get(s, [])).most_common(5))
print("\n=== train/dev reference code with a special return value; is it stated in the description?")
def specials(code):
    o = Counter()
    for n in ast.walk(ast.parse(code)):
        if isinstance(n, ast.Return):
            v = n.value
            if v is None or (isinstance(v, ast.Constant) and v.value is None): o["None"] += 1
            elif isinstance(v, ast.UnaryOp) and isinstance(v.op, ast.USub) and isinstance(v.operand, ast.Constant): o[f"-{v.operand.value}"] += 1
            elif isinstance(v, ast.Constant): o[repr(v.value)] += 1
    return o
for r in solved:
    s = specials(r["code"])
    if s and not set(s) <= {"True", "False"}: print(r["task_id"], dict(s), "|", D(r)[:190])
print("\n=== train/dev references that return fixed words (string constants), with the words' form in the description")
for r in solved:
    try: tree = ast.parse(r["code"])
    except SyntaxError: continue
    inputs = " ".join(r["test_list"])
    words = set()
    for t in r["test_list"]:
        try:
            c = ast.parse(t).body[0].test; v = ast.literal_eval(c.comparators[0])
            for x in (v if isinstance(v, (list, tuple)) else [v]):
                if isinstance(x, str) and any(isinstance(n, ast.Constant) and n.value == x for n in ast.walk(tree)): words.add(x)
        except Exception: pass
    if words: print(r["task_id"], sorted(words), "|", D(r)[:190])
print("\n=== test descriptions that name result words without quotes (2+ alternatives or a list of names)")
for r in test:
    d = D(r)
    if re.search(r"\b(?:season|zodiac|month|weekday|day name|day of the week|colou?r|animal|name of|type of|classif|category|grade|either|vowel or consonant|even or odd|positive or negative)\b", d, re.I):
        print(r["task_id"][5:], "|", d[:200], "|", str(r["inputs"])[:110])
