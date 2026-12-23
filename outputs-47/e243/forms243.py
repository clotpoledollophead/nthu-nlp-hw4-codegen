"""E243c: more training pairs for the small judge: the reference results of the train/dev tasks against general variations of their form (letter case, joined string or list, one more or one less level of brackets,
None / -1 / False for "no result", reversed or sorted order, duplicates removed, booleans as text, off by one). The same list of variations for every task; no test task is used.
Writes forms243.json: pairs like data243.json. Usage: forms243.py. Written with Claude."""
import json, random, re
from pathlib import Path
H = Path(__file__).resolve().parent; D = json.load(open(H / "data243.json")); REF = {t: json.loads(v) if isinstance(v, str) else v for t, v in json.load(open(H.parent / "e209/ref.json")).items()}
def strings(f):
    def g(v): return f(v) if isinstance(v, str) else [g(x) for x in v] if isinstance(v, list) else {k: g(x) for k, x in v.items()} if isinstance(v, dict) else v
    return lambda outs: [g(o) for o in outs]
each = lambda test, f: lambda outs: [f(o) for o in outs] if all(test(o) for o in outs) else outs
some = lambda test, f: lambda outs: [f(o) if test(o) else o for o in outs]
is_list = lambda o: isinstance(o, list); texts = lambda o: isinstance(o, list) and len(o) > 0 and all(isinstance(x, str) for x in o); number = lambda o: isinstance(o, (int, float)) and not isinstance(o, bool); nothing = lambda o: o is None or o == -1 or o is False or o == "" or o == []
def unique(o): return [x for i, x in enumerate(o) if x not in o[:i]]
def order(o):
    try: return sorted(o)
    except TypeError: return o
FORMS = {"lower case": strings(str.lower), "upper case": strings(str.upper), "capitalised": strings(str.capitalize), "joined": each(texts, " ".join), "split": each(lambda o: isinstance(o, str) and " " in o, str.split), "letters": each(texts, lambda o: [list(x) for x in o]), "one level more": each(lambda o: True, lambda o: [o]),
         "one level less": each(lambda o: is_list(o) and len(o) == 1, lambda o: o[0]), "flat": each(lambda o: is_list(o) and any(is_list(x) for x in o), lambda o: [y for x in o for y in (x if is_list(x) else [x])]), "None": some(nothing, lambda o: None), "-1": some(nothing, lambda o: -1), "False": some(nothing, lambda o: False),
         "reversed": each(is_list, lambda o: o[::-1]), "sorted": each(is_list, order), "no duplicates": each(is_list, unique), "booleans as text": each(lambda o: isinstance(o, bool), lambda o: "Yes" if o else "No"), "first item only": each(lambda o: is_list(o) and len(o) > 1, lambda o: o[0]), "number of items": each(is_list, len), "one more": each(number, lambda o: o + 1), "text": each(number, str)}
def calls(text, inputs, a, b):
    cut = lambda s, n=240: s if len(s) <= n else s[:n * 2 // 3] + " ... " + s[-n // 3:]; name = re.search(r"def\s+(\w+)", text).group(1); d = [i for i, (x, y) in enumerate(zip(a, b)) if json.dumps(x) != json.dumps(y)]; d = sorted(sorted(d, key=lambda i: len(inputs[i]) + len(repr(a[i])) + len(repr(b[i])))[:2])
    return [(cut(name + re.sub(r",\s*\)$", ")", inputs[i].strip())), cut(repr(a[i])), cut(repr(b[i]))) for i in d]
if __name__ == "__main__":
    import ast
    RAW = {r["task_id"]: r for f in ("train", "dev") for r in map(json.loads, open(H.parents[1] / f"data/{f}.jsonl"))}; INP = {}
    for t in REF:
        L = []
        for test in (ast.literal_eval(RAW[t]["test_list"]) if isinstance(RAW[t]["test_list"], str) else RAW[t]["test_list"]):
            c = next((n for n in ast.walk(ast.parse(test)) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == RAW[t]["entry_point"]), None); L.append("(" + ", ".join(ast.unparse(a) for a in c.args) + ")" if c else None)
        INP[t] = L
    rnd, pairs, used = random.Random(2026), [], {}
    for key, v in D["tasks"].items():
        t = key.split("|")[1]; a = REF[t]
        if len(INP.get(t, [])) != len(a) or None in INP[t]: continue
        seen, L = {json.dumps(a)}, []
        for n, f in FORMS.items():
            b = f(a); k = json.dumps(b)
            if k not in seen and len(b) == len(a): seen.add(k); L.append((n, b))
        rnd.shuffle(L)
        for n, b in L[:6]: pairs.append({"task": key, "calls": calls(v["text"], INP[t], a, b), "form": n}); used[n] = used.get(n, 0) + 1
    json.dump(pairs, open(H / "forms243.json", "w")); print(len(pairs), "pairs from", len({p["task"] for p in pairs}), "task versions |", dict(sorted(used.items(), key=lambda x: -x[1]))); print(json.dumps(pairs[7], ensure_ascii=False))
