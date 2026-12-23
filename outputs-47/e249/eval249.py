"""E249 (also for other checks that end in a program): runs the programs of the checks and replaces V87's answer if enough checks return the same new results: at least 3 of 4 (one model) or 5 of 8 (two models).
test: measured with the blind reading of E248 (141 before; passes with at least 145 and worse <= better / 3). style / orig: right answers of the labelled tasks (V87 115 / 104; style must stay >= 114).
Usage: eval249.py test|style|orig ANSWERS.jsonl [ANSWERS.jsonl ...]. Written with Claude."""
import os, sys; PART9 = sys.argv[1]; FILES9 = [os.path.abspath(p) for p in sys.argv[2:]]; sys.argv = sys.argv[:1]; H9 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H9, "../e248")); from eval248 import *
sys.path[:0] = ["../e213", "../e221"]; from common213 import g, ROW, VAL, KNOWN; import re
rows9 = {"test": ROW, "orig": ROW, "style": VAL}[PART9]; ANS = {}; STORE = f"{H9}/outs_{PART9}.json"; D9 = json.load(open(STORE)) if os.path.exists(STORE) else {}; NAMES = [os.path.basename(p) for p in FILES9]; cut9 = Counter()
for p, n in zip(FILES9, NAMES):
    for r in map(json.loads, open(p)): k = r["id"].split("|")[-1]; ANS[f"{n}|{k}"] = r["texts"]; cut9[n] += sum(r["cut"])
def run9(k): t = k.split("|")[1]; return [(lambda c: g["collect_outputs"](rows9[t], c) if c else [])(g["clean_code"]("```python\n" + re.findall(r"```(?:python|py)?[ \t]*\n(.*?)\n[ \t]*```", x, re.S | re.I)[-1] + "\n```" if "```" in x and re.findall(r"```(?:python|py)?[ \t]*\n(.*?)\n[ \t]*```", x, re.S | re.I) else x, rows9[t])) for x in ANS[k]]
todo = [k for k in ANS if k not in D9]
for k, o in zip(todo, g["sandbox_pool"].map(run9, todo)): D9[k] = o
json.dump(D9, open(STORE, "w"))
if PART9 == "test": old = read(f"{O8}/submission-v87.csv")
else: old = {k.split("|")[1]: v for k, v in json.load(open(f"{O8}/e244/lab.winners.json")).items() if k.startswith(PART9 + "|")}; REF9 = {t: V.K(json.loads(v) if isinstance(v, str) else v) for t, v in json.load(open(f"{O8}/e209/ref.json")).items()}
def new9(ns, t, need):
    c = Counter(V.K(o) for n in ns for o in D9.get(f"{n}|{t}", []) if o and not V.none(o)); k, m = c.most_common(1)[0] if c else (None, 0); return next(o for n in ns for o in D9.get(f"{n}|{t}", []) if o and V.K(o) == k) if k and m >= need and k != V.K(old[t]) else None
num9 = lambda L: " ".join(sorted((t[5:] for t in L), key=int)) or "-"; OUT9 = {}
SPL = json.load(open(f"{O8}/e247/split247lm.json")) if os.path.exists(f"{O8}/e247/split247lm.json") else None
def line(name, ns, need):
    T = {k.split("|")[1] for k in ANS if k.split("|")[0] in ns}; ch = {t: o for t in T if (o := new9(ns, t, need))}
    if PART9 == "test":
        base = right(old); n = right({**old, **ch}); up, dn = n - base, base - n; OUT9[name] = ch; print(f"{name:44s} {len(ch):3d} changes | reading {len(base)} -> {len(n)}: better {num9(up)} | worse {num9(dn)} | other {num9(t for t in ch if t not in up and t not in dn)}", "| PASSES" if len(n) >= len(base) + 4 and len(dn) * 3 <= len(up) else "")
    else:
        base = {t for t in old if V.K(old[t]) == REF9[t]}; n = {t for t in old if V.K(ch.get(t, old[t])) == REF9[t]}; print(f"{name:44s} {len(ch):3d} changes | right {len(base)} -> {len(n)}: better {num9(n - base)} | worse {num9(base - n)}")
for n in NAMES: print(n, "tasks", sum(k.startswith(n + "|") for k in ANS), "cut", cut9[n], "| no program or failed:", sum(not o for k in ANS if k.startswith(n + "|") for o in D9[k]))
for n in NAMES:
    for need in (2, 3, 4): line(f"{n[:-6]} >= {need} of 4", [n], need)
if len(NAMES) > 1:
    for need in (4, 5, 6): line(f"all {len(NAMES)} files, >= {need} of {4 * len(NAMES)}", NAMES, need)
if PART9 == "test": json.dump(OUT9, open(f"{H9}/changes_{'_'.join(n[5:-6] for n in NAMES)}.json", "w"))
