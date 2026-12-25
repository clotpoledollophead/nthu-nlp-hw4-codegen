"""E401, CPU part: solved comparisons as examples for the quick judge. Pool: one pair of results per labelled task (train/dev, original sentences) of which exactly one is what the reference solution returns. For every new comparison the pool is ordered by (1) the same kind of difference between the two results (form only: other type, other order, one item more, one off, ...),
(2) similar words in the description; the task itself and tasks with the same function name are left out. Writes pool401.json and ask401.json. Usage: DROP=... make401.py. Written with Claude."""
import os, sys, json, re, hashlib; from collections import Counter; H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7); __file__ = f"{O7}/e396/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\":")[0], "count396", "exec"), globals())
SETS = ("short2", "orig", "test"); CUT = ("\n\nHow such phrases are meant in this collection", "\n\nCompare both results with the description"); TEXT, C4 = {}, {}
for m in SETS:
    C4[m] = json.load(open(f"{O7}/v89nb/cache/comp_{m}_dj.json"))
    for kind in ("with_rules", "without_rules"):
        for l in open(f"{O7}/v89nb/cache/dump_{kind}_{m}_dj.jsonl"):
            r = json.loads(l); s = r["messages"][-1]["content"]; TEXT[(m, r["key"])] = s[: min(i for i in map(s.find, CUT) if i > 0)]
def form(x):
    if isinstance(x, bool): return "yes/no"
    if isinstance(x, (int, float)): return "number"
    if x is None or isinstance(x, str): return "none" if x is None else "text"
    if isinstance(x, dict): return "dict"
    return "nested list" if any(isinstance(i, list) for i in x) else "list"
def flat(x): return [z for i in x for z in (flat(i) if isinstance(i, list) else [i])]
def differ(a, b):
    f, g = form(a), form(b); S7 = lambda v: sorted(json.dumps(i, sort_keys=True) for i in v)
    if f != g: return "type", " / ".join(sorted((f, g)))
    if f == "yes/no": return "value", "yes/no"
    if f == "number": return "value", "one off" if abs(a - b) == 1 else "other number"
    if f == "text": return "value", "case" if a.lower() == b.lower() else "spaces" if re.sub(r"\s", "", a) == re.sub(r"\s", "", b) else "text order" if sorted(a) == sorted(b) else "other text"
    if f == "dict": return "value", "dict"
    if S7(a) == S7(b): return "list", "order"
    if S7(map(str, flat(a))) == S7(map(str, flat(b))): return "list", "grouping or order inside"
    x, y = Counter(S7(a)), Counter(S7(b)); return "list", "some items missing" if not (x - y) or not (y - x) else "same length" if len(a) == len(b) else "other items"
def kind(new, old):
    k = Counter(differ(a, b) for a, b in zip(json.loads(new), json.loads(old)) if json.dumps(a, sort_keys=True) != json.dumps(b, sort_keys=True)); return k.most_common(1)[0][0]
words = lambda s: re.findall(r"[a-z]+", re.sub(r"([a-z])([A-Z])", r"\1 \2", s).replace("_", " ").lower()); sentence = lambda text: text.split("\n\nTwo programs were written")[0]; name = lambda text: re.findall(r"def (\w+)", text)[-1].lower()
pool = {}
for k, c in C4["orig"].items():
    t = k.split("|")[0]; ref = V.K(L["orig"][t]["ref"]); a, b = V.K(json.loads(c["new"])) == ref, V.K(json.loads(c["old"])) == ref
    if a == b or ("orig", f"{k}|old first") not in TEXT: continue
    rank = (a, c.get("evidence") or -99)  # a right rival first; otherwise the wrong rival with the strongest evidence
    if t not in pool or rank > pool[t]["rank"]: pool[t] = {"task": t, "rank": rank, "key": k, "right": "new" if a else "old", "kind": kind(c["new"], c["old"]), "texts": {o: TEXT[("orig", f"{k}|{o}")] for o in ("old first", "new first")}}
for p in pool.values(): p.pop("rank"); p["name"] = name(p["texts"]["old first"]); p["words"] = words(sentence(p["texts"]["old first"]).replace("Implement this Python function:", "").replace("def ", "")); p["flip"] = int(hashlib.md5(p["task"].encode()).hexdigest(), 16) % 2
df = Counter(w for p in pool.values() for w in set(p["words"])); N7 = len(pool)
def vec(ws): v = {w: n * math.log((N7 + 1) / (df.get(w, 0) + .5)) for w, n in Counter(ws).items()}; z = math.sqrt(sum(x * x for x in v.values())) or 1; return {w: x / z for w, x in v.items()}
for p in pool.values(): p["vec"] = vec(p["words"])
def ranked(text, kd, task):
    v = vec(words(sentence(text).replace("Implement this Python function:", "").replace("def ", ""))); n = name(text); out = []
    for p in pool.values():
        if p["task"] == task or p["name"] == n: continue
        s = (1.0 if p["kind"] == kd else .5 if p["kind"][0] == kd[0] else 0) + sum(x * p["vec"].get(w, 0) for w, x in v.items()); out.append((round(s, 6), p["task"]))
    return [t for _, t in sorted(out, reverse=True)]
if __name__ == "__main__":
    one = json.load(open(f"{O7}/e400/ask400.json")); ask = []
    for m in SETS:
        for k, c in C4[m].items():
            if not c["own"] or ("%s" % m, f"{k}|old first") not in TEXT: continue
            if m == "short2" and k not in D[m]: continue
            r = ranked(TEXT[(m, f"{k}|old first")], kind(c["new"], c["old"]), k.split("|")[0]); ask.append({"set": m, "key": k, "stage": 1 if k in one.get(m, []) else 2, "kind": kind(c["new"], c["old"]), "texts": {o: TEXT[(m, f"{k}|{o}")] for o in ("old first", "new first")}, "demos": r[:24]})
    json.dump({t: {x: p[x] for x in ("task", "key", "right", "kind", "texts", "flip")} for t, p in pool.items()}, open(f"{H7}/pool401.json", "w")); json.dump(ask, open(f"{H7}/ask401.json", "w"))
    print(len(pool), "solved comparisons; right one is the rival in", sum(p["right"] == "new" for p in pool.values()), "| flips", sum(p["flip"] for p in pool.values())); print("kinds in the pool:", Counter(p["kind"] for p in pool.values()).most_common())
    for m in SETS: A = [a for a in ask if a["set"] == m]; print(m, len(A), "comparisons, first stage", sum(a["stage"] == 1 for a in A), "| same kind among the first 8 examples:", round(sum(pool[t]["kind"] == a["kind"] for a in A for t in a["demos"][:8]) / 8 / len(A), 2), Counter(a["kind"] for a in A).most_common(6))
