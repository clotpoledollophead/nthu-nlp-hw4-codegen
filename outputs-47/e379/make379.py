"""E379 (b), the user's question of 12-25 ("a phrase can mean two things: can we fix this by looking at the input"): the comparison of step 9 for the short descriptions once more, but the judge looks at the inputs before it compares. The author chose the calls so that the finished function has something to do; a reading under which it would return its
input unchanged, or the same for every call, is probably not the one that was meant. (Example from the practice set: "extract unique elements from a list of tuples"; all tuples of the calls differ, but some numbers occur in several tuples. The judge read "unique tuples", under which the function would do nothing.)
The prompts are those of v89nb/collect89.py (cache/dump_*.jsonl, the version that is used: with the chosen rules, without rules if none was chosen) with one more paragraph between the rules and the question: all calls, and what to look for. The same text for every task; only the inputs that every program gets anyway, no results.
Usage: make379.py -> in379_lab.jsonl, in379_prac.jsonl, in379_test.jsonl. Written with Claude."""
import importlib.util, json, os, re, sys
HERE_ = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(HERE_); C_ = f"{O7}/v89nb/cache"; sys.argv = ["x"]
spec = importlib.util.spec_from_file_location("make368", f"{O7}/e368/make368.py"); M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
ROW, own, g = M.ROW, M.own, M.g; KEEP = set(json.load(open(f"{O7}/e308/kept308_form.json")))
def calls(row): return "".join(g["shorten"](row["entry_point"] + re.sub(r",\s*\)$", ")", x), 300) + "\n" for x in row["inputs"][:5])
LOOK = """These are the calls with which the author of the exercise tried out the finished function:

{calls}
Look at these inputs first. The author chose them so that the function has something to do. What do they contain that can matter for the description: values that occur more than once, negative numbers, items of different lengths or kinds, upper and lower case, an argument like k or n? If the description can be read in more than one way, ask for each reading what the function would do with exactly these inputs. A reading under which it would return its input unchanged, return the same for every call, or ignore something that was put into the inputs on purpose is probably not what the author meant. A reading under which all parts of the inputs matter probably is.

Then compare both results with the description, phrase by phrase, in the reading that fits the inputs."""
OLD = "Compare both results with the description, phrase by phrase."
def look(text, row):
    assert text.count(OLD) == 1, text[-900:]; return text.replace(OLD, LOOK.format(calls=calls(row)))
for name, mode, tag, keep in (("lab", "orig", "n92", lambda t: True), ("prac", "short2", "x", lambda t: t in KEEP), ("test", "test", "n92", lambda t: own[t])):
    D = {}
    for step in ("with_rules", "without_rules"):
        for r in map(json.loads, open(f"{C_}/dump_{step}_{mode}_{tag}.jsonl")):
            t = r["key"].split("|")[0]
            if keep(t): D.setdefault(r["key"], look(r["messages"][0]["content"], ROW[t]))
    open(f"{HERE_}/in379_{name}.jsonl", "w").write("".join(json.dumps({"id": f"{mode}|{k}", "messages": [{"role": "user", "content": x}]}) + "\n" for k, x in D.items())); print(name, len(D), "prompts")
    if name == "prac": print(D["MBPP/140|0|old first"])
