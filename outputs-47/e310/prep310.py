"""E310 (the user's idea of a small LoRA model, with more training data): the judge of E243 (Qwen3.5-2B, "which of two results does the author want?") also learns from the test's own exact descriptions. E308 has a short sentence for each of
them, and version 89's answer for the exact sentence serves as the label, so 242 more tasks show how the authors of this collection settle order, counting, form of the result and special cases. No answer key of the test is involved.
Training pairs: E243's 948 pairs of the labelled tasks + for every practice task the label against up to 5 wrong results of the programs written for the short sentence (key short2|TASK) and up to 3 results that version 89 turned down for
the exact sentence (key exact2|TASK). Examples in the question: the 3 most similar solved tasks, labelled ones or other practice tasks with version 89's results. Five folds by task; the practice tasks are judged by a model that has not
seen them, the disputed short test descriptions (key test|TASK) by the model trained on everything. Usage: prep310.py -> data310.json. Written with Claude."""
import csv, json, os, random, re, sys; sys.argv = ["x"]; HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path[:0] = ["../e213", "../e221"]
from common213 import *
sys.path.insert(0, "../e248"); from eval248 import V
from collections import Counter, defaultdict
csv.field_size_limit(10 ** 9); D = json.load(open("../e243/data243.json")); L = json.load(open("../v89nb/cache/lab89.json")); SHORT = json.load(open("../e308/short308.json")); KEEP = json.load(open("../e308/kept308.json"))
NOW = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open("../submission-v89.csv"))}; CT = json.load(open("../v89nb/cache/comp_test_v.json"))
cutx = lambda s, n=240: s if len(s) <= n else s[:n * 2 // 3] + " ... " + s[-n // 3:]
def text_of(row): return " ".join(re.sub(r"https?://\S+", "", row["prompt"].split("\n\nImplement")[0]).split())
def body(row, sentence): return sentence + "\n\nImplement" + row["prompt"].partition("\n\nImplement")[2].split("\n\nIt will be called")[0].rstrip()
def call(row, i): return cutx(row["entry_point"] + re.sub(r",\s*\)$", ")", row["inputs"][i].strip()))
def calls(row, a, b):
    d = [i for i, (x, y) in enumerate(zip(a, b)) if V.K([x]) != V.K([y])]; js = lambda v: cutx(repr(v)); d = sorted(sorted(d, key=lambda i: len(row["inputs"][i]) + len(js(a[i])) + len(js(b[i])))[:2])
    return [(call(row, i), js(a[i]), js(b[i])) for i in d]
words = lambda s, row: set(re.findall(r"[a-z]+", (s + " " + row["entry_point"].replace("_", " ")).lower())) - set("write a an the python function to of in and or is given using use by with for from".split())
rnd = random.Random(310); order = KEEP[:]; rnd.shuffle(order); fold = {t: i % 5 for i, t in enumerate(order)}
tasks, pairs, solved = dict(D["tasks"]), [dict(p) for p in D["pairs"]], dict(D["solved"]); opts = {}
for t in KEEP: solved[t] = SHORT[t] + "\n   " + "\n   ".join(cutx(f"{call(ROW[t], i)} -> {NOW[t][i]!r}", 260) for i in sorted(range(len(NOW[t])), key=lambda i: len(ROW[t]["inputs"][i]) + len(repr(NOW[t][i])))[:2])
BAG = {t: words(SHORT[t], ROW[t]) if t in SHORT else words(text_of(RAW[t] if "prompt" in RAW[t] else ROW[t]), ROW[t]) for t in solved if solved[t]}
def similar(t, sentence, n=40): b = words(sentence, ROW[t]); return sorted((x for x in BAG if x != t), key=lambda x: (-len(b & BAG[x]) / max(1, len(b | BAG[x])), int(x[5:])))[:n]
for k, x in list(tasks.items()): m, t = k.split("|"); tasks[k] = dict(x, similar=similar(t, text_of(dict(ROW[t], prompt=x["text"]))))
items = [(t, s, c) for t in KEEP for s in ("c7", "q3", "q3first", "q35") for c in L["short2"][t][s]]; outs = list(g["sandbox_pool"].map(lambda i: g["collect_outputs"](ROW[i[0]], i[2]), items)); R = defaultdict(dict); n_ = Counter((t, s) for t, s, _ in items)
for (t, s, _), o in zip(items, outs):
    if o and not V.none(o) and len(o) == len(NOW[t]): R[t].setdefault(V.K(o), [o, 0.0])[1] += 1 / n_[t, s]
down = defaultdict(dict)
for k, c in CT.items():
    for x in ("new", "old"): down[k.split("|")[0]][V.K(json.loads(c[x]))] = json.loads(c[x])
for t in KEEP:
    y = V.K(NOW[t]); row = ROW[t]
    for key, sentence, wrong in ((f"short2|{t}", SHORT[t], [o for k, (o, w) in sorted(R[t].items(), key=lambda x: -x[1][1]) if k != y][:5]), (f"exact2|{t}", text_of(row), [o for k, o in down[t].items() if k != y and len(o) == len(NOW[t])][:3])):
        tasks[key] = {"text": body(row, sentence), "similar": similar(t, sentence), "fold": fold[t]}; pairs += [{"task": key, "calls": calls(row, NOW[t], o), "weight": 1.0} for o in wrong]
def options(m, C, sentence, f=None):
    G = defaultdict(list)
    for k, c in C.items(): G[k.split("|")[0]].append(c)
    for t, cs in G.items():
        key = f"{m}|{t}"; keys = [cs[0]["old"]] + [c["new"] for c in cs]; old = json.loads(cs[0]["old"])
        if key not in tasks: tasks[key] = {"text": body(ROW[t], sentence(t)), "similar": similar(t, sentence(t)), "fold": -1 if f is None else f[t]}
        opts[key] = {"keys": keys, "pairs": [[i + 1, 0, calls(ROW[t], json.loads(c["new"]), old)] for i, c in enumerate(cs) if len(json.loads(c["new"])) == len(old)]}
options("orig", json.load(open("../v89nb/cache/comp_orig_v.json")), lambda t: text_of(ROW[t])); options("test", {k: c for k, c in CT.items() if c["own"]}, lambda t: text_of(ROW[t]))
p = Path("../v89nb/cache/comp_short2_x.json")
if p.exists(): options("short2", {k: c for k, c in json.load(open(p)).items() if k.split("|")[0] in fold}, lambda t: SHORT[t], fold)
pairs = [p for p in pairs if p["calls"]]; json.dump({"tasks": tasks, "solved": solved, "pairs": pairs, "options": opts}, open("data310.json", "w"))
print(len(pairs), "training pairs:", dict(Counter(p["task"].split("|")[0] for p in pairs)), "| tasks", dict(Counter(k.split("|")[0] for k in tasks)), "| to judge", {m: (sum(k.startswith(m) for k in opts), sum(len(o["pairs"]) for k, o in opts.items() if k.startswith(m))) for m in ("orig", "short2", "test")})
k = next(k for k in opts if k.startswith("test")); print(tasks[k]["text"], "\n", "\n".join(solved[x] for x in tasks[k]["similar"][:3])); print(opts[k]["pairs"][0])
