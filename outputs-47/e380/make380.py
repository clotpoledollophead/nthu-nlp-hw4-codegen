"""E380, the user's question of 12-25 ("right idea, wrong form or order of the result: can we use a checker"): a checker that looks only at the form. It gets the comparisons of short descriptions in which both results hold the same values on every call that differs (or on some of them) and differ only in order, nesting, letter case or number/text.
The sentence does not settle such a point, so the checker (Qwen3.5-9B) is asked which form comes out of the simplest program by itself, and it sees what the programs of the eight most similar solved tasks return (train and dev, their own asserts; a task never sees itself). The earlier checkers judged whole answers and shared the misreading of the writers (E219, E220, E244, E351).
The same text for every task; which comparisons are asked is decided by the two results alone. Usage: make380.py -> in380_lab.jsonl, in380_prac.jsonl, in380_test.jsonl and kinds380.json. Written with Claude."""
import ast, importlib.util, json, os, re, sys
from collections import Counter
HERE_ = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(HERE_); C_ = f"{O7}/v89nb/cache"; sys.argv = ["x"]
spec = importlib.util.spec_from_file_location("make368", f"{O7}/e368/make368.py"); M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
ROW, own, g, clean, sig = M.ROW, M.own, M.g, M.words_, M.sig; KEEP = set(json.load(open(f"{O7}/e308/kept308_form.json"))); R = os.path.dirname(O7)
SOLVED = [r for f in ("train", "dev") for r in map(json.loads, open(f"{R}/data/{f}.jsonl"))]
def atoms(v):
    if isinstance(v, dict): return [a for k, x in v.items() for a in atoms(k) + atoms(x)]
    if isinstance(v, list): return [a for x in v for a in atoms(x)]
    if isinstance(v, str):
        try: return [str(round(float(v), 6))]
        except ValueError: return [v.strip().lower()]
    return [str(v)] if isinstance(v, bool) or v is None else [str(round(float(v), 6))]
def kind(new, old):
    a, b = json.loads(new), json.loads(old); d = [(x, y) for x, y in zip(a, b) if json.dumps(x) != json.dumps(y)]; n = sum(Counter(atoms(x)) == Counter(atoms(y)) for x, y in d); return "form" if n == len(d) else "mixed" if n else "values"
words = lambda p: set(re.findall(r"[a-z]+", p.lower()))
def solved_result(r):
    """'call -> result' of the first assert, as the author wrote it."""
    try: t = ast.parse(r["test_list"][0]).body[0].test
    except (SyntaxError, IndexError, AttributeError): return None
    if not (isinstance(t, ast.Compare) and isinstance(t.left, ast.Call) and len(t.ops) == 1 and isinstance(t.ops[0], ast.Eq)): return None
    x = f"{ast.unparse(t.left)} -> {ast.unparse(t.comparators[0])}"; return x if len(x) < 260 else None
def examples(t, sentence, n=8):
    w = words(sentence); S = sorted(((-len(w & words(clean(r["prompt"]))) / max(1, len(w | words(clean(r["prompt"])))), i, r) for i, r in enumerate(SOLVED) if r["task_id"] != t and solved_result(r)), key=lambda x: x[:2])[:n]
    return "".join(f"- {clean(r['prompt'])}\n  {solved_result(r)}\n" for _, _, r in S)
ASK = """On {some} calls both programs return the same values. The two results differ only in their form: the order of the items, the nesting of lists and tuples, the letter case, or numbers against text. The description may leave this open. Then the right form is the one that the author's own program returns by itself.

Similar tasks of the same collection, each with one call and what the author's program returns:
{examples}
Find the form of the author's program:
1. Say in one line at which point the two forms differ, and whether the description settles it. If it does, follow the description.
2. If not, write the shortest program that an author of such small exercises would write for this description, with these parameter names, without any extra sorting or conversion (at most eight lines).
3. Work out the first call with this program and note the exact order, nesting and kind of the values that it returns. Compare them with the two results, and with how the authors of the similar tasks return such results.

A result is correct if it has the form of the author's program. End with one line: "Correct: A" or "Correct: B"."""
KIND = {}
for name, mode, tag, keep in (("lab", "orig", "n92", lambda t: True), ("prac", "short2", "x", lambda t: t in KEEP), ("test", "test", "n92", lambda t: own[t])):
    comp = json.load(open(f"{C_}/comp_{mode}_{tag}.json")); D = {}
    for step in ("with_rules", "without_rules"):
        for r in map(json.loads, open(f"{C_}/dump_{step}_{mode}_{tag}.jsonl")):
            k = r["key"].rsplit("|", 1)[0]; t = k.split("|")[0]
            if not keep(t) or r["key"] in D: continue
            q = kind(comp[k]["new"], comp[k]["old"]); KIND[f"{mode}|{k}"] = q
            if q == "values": continue
            x = r["messages"][0]["content"]
            for end in ("\n\nHow such phrases are meant in this collection of tasks", "\n\nCompare both results with the description"): x = x.split(end)[0]
            D[r["key"]] = x + "\n\n" + ASK.format(some="all these" if q == "form" else "some", examples=examples(t, x.split("\n\nImplement")[0]))
    open(f"{HERE_}/in380_{name}.jsonl", "w").write("".join(json.dumps({"id": f"{mode}|{k}", "messages": [{"role": "user", "content": x}]}) + "\n" for k, x in D.items())); print(name, len(D), "prompts,", len({k.split('|')[0] for k in D}), "tasks")
    if name == "prac": print(D[sorted(D)[2]])
json.dump(KIND, open(f"{HERE_}/kinds380.json", "w"))
s = open(f"{O7}/v89nb/store/compare_worker.py").read(); a = "max_tokens=900)}[kind]"; assert s.count(a) == 1
open(f"{HERE_}/worker380.py", "w").write("# compare_worker.py of the notebook with room for a short program before the verdict (E380)\n" + s.replace(a, "max_tokens=1600)}[kind]"))
