"""E416, reading only: every short test description next to its most similar solved task (train/dev, reference result) or precise test description (our answer).
Usage: sibling416.py CSV [least similarity]. Written with Claude."""
import ast, collections, csv, json, math, os, re, sys
H4 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H4); csv.field_size_limit(10**9); own = json.load(open(f"{O7}/v89nb/own89.json")); SUB = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(sys.argv[1]))}; least = float(sys.argv[2]) if len(sys.argv) > 2 else .5
LAB = json.load(open(f"{O7}/v89nb/cache/lab89.json"))["orig"]; rows = {}
for f in ("train", "dev", "test"):
    for l in open(f"{O7}/../data/{f}.jsonl"): r = json.loads(l); rows[r["task_id"]] = r
STOP = set("write a an the function python to of in from given for and or by is are using that which with on its it as if be can two all each".split())
def words(r):
    s = r["prompt"].split("\n")[0]; n = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", r["entry_point"]).lower().split("_")
    w = [re.sub(r"(ies)$", "y", x) for x in re.findall(r"[a-z]+", s.lower())] + n; w = [x[:-1] if x.endswith("s") and len(x) > 3 else x for x in w]; return collections.Counter(x for x in w if x not in STOP and len(x) > 1)
W = {t: words(r) for t, r in rows.items()}; df = collections.Counter(x for w in W.values() for x in w); idf = {x: math.log(len(W) / n) for x, n in df.items()}
norm = {t: math.sqrt(sum((n * idf[x]) ** 2 for x, n in w.items())) or 1 for t, w in W.items()}; sim = lambda a, b: sum(n * W[b][x] * idf[x] ** 2 for x, n in W[a].items() if x in W[b]) / norm[a] / norm[b]
def first(t):
    r = rows[t]
    if r.get("inputs"): i = min(range(len(r["inputs"])), key=lambda i: len(r["inputs"][i])); return r["inputs"][i], SUB[t][i]
    a = min(r["test_list"], key=len); return a.replace("assert ", "")[:120], None
pool = [t for t in rows if (t in LAB or (t in SUB and not own[t]))]; n = 0
for t in sorted((t for t in SUB if own[t]), key=lambda t: int(t[5:])):
    s, b = max((sim(t, x), x) for x in pool)
    if s < least: continue
    n += 1; i, o = first(t); j, q = first(b); cut = lambda x, k: x if len(x) <= k else x[:k] + "…"
    print(f"{t[5:]} [{s:.2f}] {cut(rows[t]['prompt'].split(chr(10))[0][17:].replace('function to ', ''), 120)} | {cut(i, 70)} -> {cut(json.dumps(o), 60)}\n      {b[5:]}{'*' if b in LAB else ''} {cut(rows[b]['prompt'].split(chr(10))[0][17:].replace('function to ', ''), 150)} | {cut(j, 100)}{'' if q is None else ' -> ' + cut(json.dumps(q), 60)}")
print(n, "pairs; * = solved task of train/dev")
