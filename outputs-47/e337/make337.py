"""E337: plain completions of the 7B (evidence P of the short descriptions) with a larger pool of solved tasks. The solved train/dev tasks are only 132. The test itself has 344 exact descriptions on which version 92 is almost always right; for 240 of them
E308 has a short sentence written by Qwen3.5-9B. So a pair "short sentence -> program that does what the exact description says" shows how a short sentence of this collection is meant (what comes back if nothing is found, the order, the form of the result).
The prompt is the one of step 8 with 16 instead of 8 tasks: the 8 most similar solved train/dev tasks and the 8 most similar tasks of this pool, the most similar one of all last. Not the task itself, no reference answers of the test, the same form for every task.
Difference to E307: there the test tasks came with their exact description and only the 162 tasks on which all programs agree. Usage: make337.py [NAME K_POOL K_SOLVED] -> in337.jsonl (orig: disputed labelled tasks with their own sentences; test: disputed short
descriptions; short2: the practice set). Written with Claude."""
import json, os, sys; ARG = sys.argv[1:]; sys.argv = ["x"]; HERE = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(HERE); os.chdir(f"{O7}/e240"); sys.path[:0] = [f"{O7}/e240", f"{O7}/e233", f"{O7}/e213", f"{O7}/e221", f"{O7}/e216"]
from prep240 import *
NAME, KP, KS = (ARG[0], int(ARG[1]), int(ARG[2])) if ARG else ("in337", 8, 8); POOL = json.load(open(f"{HERE}/pool337.json")); W_ = g["words"]; SHORT = json.load(open(f"{O7}/e308/short308.json")); KEPT = json.load(open(f"{O7}/e308/kept308.json"))
HEAD = "# Python functions of one collection. Every function does exactly what its task says.\n\n"; line = lambda row, text: text + " def " + sig(row)  # sentence, function name and parameters
near = lambda a, b: len(a & b) / max(len(a | b), 1); PW = {t: W_(line(ROW[t], x[0])) for t, x in POOL.items()}
def prompt337(row, sentence):
    target = W_(line(row, sentence)); pool = sorted((t for t in POOL if t != row["task_id"] and len(POOL[t][1]) < 1200), key=lambda t: (-near(target, PW[t]), int(t[5:])))[:KP]
    solved = sorted((t for t in SOLVED if t != row["task_id"] and len(SOLVED[t]["code"]) < 1200), key=lambda t: (-near(target, W_(line(ROW[t], clean(RAW[t]["prompt"])))), int(t[5:])))[:KS]
    parts = [(near(target, PW[t]), header(ROW[t], POOL[t][0]) + POOL[t][1].strip("\n") + "\n") for t in pool] + [(near(target, W_(line(ROW[t], clean(RAW[t]["prompt"])))), one(t)) for t in solved]
    return HEAD + "\n\n".join(x for _, x in sorted(parts, key=lambda p: p[0])) + "\n\n" + header(row, sentence)
C = {m: json.load(open(f"{O7}/v89nb/cache/comp_{m}_n92.json")) for m in ("test", "orig")}; dis = lambda m: sorted({k.split("|")[0] for k, c in C[m].items() if m != "test" or c["own"]}, key=lambda t: int(t[5:]))
jobs = [("orig", t, clean(ROW[t]["prompt"])) for t in dis("orig")] + [("test", t, clean(ROW[t]["prompt"])) for t in dis("test")] + [("short2", t, SHORT[t]) for t in KEPT]
L = [{"id": f"raw|{s}|{t}", "text": prompt337(ROW[t], x)} for s, t, x in jobs]
for (s, t, x), r in zip(jobs, L): assert r["text"].count(header(ROW[t], x).split("\n")[0]) >= 1 and (s != "short2" or clean(ROW[t]["prompt"]) not in r["text"] or clean(ROW[t]["prompt"]) == x), (s, t)
open(f"{HERE}/{NAME}.jsonl", "w").write("".join(json.dumps(x) + "\n" for x in L)); n = sorted(len(x["text"]) for x in L); from collections import Counter; print(dict(Counter(s for s, _, _ in jobs)), "prompts; characters: median", n[len(n) // 2], "longest", n[-1])
old = lambda row, x: max(near(W_(line(row, x)), W_(line(ROW[t], clean(RAW[t]["prompt"])))) for t in SOLVED if t != row["task_id"]); new = lambda row, x: max(near(W_(line(row, x)), PW[t]) for t in POOL if t != row["task_id"]); import statistics as st
for s in ("orig", "test", "short2"): v = [(old(ROW[t], x), new(ROW[t], x)) for q, t, x in jobs if q == s]; print(s, "similarity of the most similar task: solved train/dev", round(st.mean(a for a, _ in v), 3), "| test pool", round(st.mean(b for _, b in v), 3), "| pool more similar in", sum(b > a for a, b in v), "of", len(v))
print(L[90]["text"][-1900:])
