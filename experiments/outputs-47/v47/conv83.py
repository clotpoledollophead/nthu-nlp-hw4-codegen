"""E207 analysis: on the vague versions, who guesses the conventions the course states? conv83.py [show]. Written with Claude."""
import csv, json, re, sys
from collections import Counter
from pathlib import Path
import style79 as S, try73 as T
F = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open("../submission-v80.csv"))}
A = {s: json.load(open(f"../v83/{s}.json")) for s in ("c7", "q3", "q35") if Path(f"../v83/{s}.json").exists()}
W = {"c7": 1, "q3": 10, "q35": 10}; KK = lambda k: (lambda o: T.K(o) if not any(isinstance(v, int) and abs(v) > 1e300 for v in (o if isinstance(o, list) else [])) else k)(json.loads(k)); SHOW = "show" in sys.argv
ids = [t for t in next(iter(A.values())) if t in F and not t.endswith("/865")]; d = lambda t: " ".join(S.D(S.test[t]).split())[17:]
def top(t, s):
    c = Counter(KK(k) for k in A[s].get(t, []) if k); return c.most_common(1)[0] if c else (None, 0)
print(len(ids), "tasks; the precise version's answer is the yardstick")
for s in A: print(f"  {s}: majority right {sum(top(t, s)[0] == T.K(F[t]) for t in ids)}, right somewhere {sum(any(k and KK(k) == T.K(F[t]) for k in A[s].get(t, [])) for t in ids)}")
# (A) the value for "nothing found"
nf = re.compile(r"\bor (-1|None|False|the string '-1')\b|otherwise (None|\(False,-1\))|returning 0\.0|null character")
def bad_calls(t):  # calls where the precise answer is the special value that the description names
    x = d(t); want = [None] if re.search(r"\bor None\b|otherwise None", x) else ["-1"] if "the string '-1'" in x else [-1] if re.search(r"\bor -1\b", x) else [False] if "or False" in x else [[False, -1]] if "(False,-1)" in x else ["\0"] if "null character" in x else [0.0]
    return [i for i, v in enumerate(F[t]) if any(v == w and type(v) == type(w) for w in want)]
name = lambda v: json.dumps(v)[:14]
print("\n(A) value when nothing is found"); score = Counter(); dis = Counter()
for t in ids:
    if not nf.search(d(t)): continue
    B = bad_calls(t)
    if not B: continue
    i = B[0]; row = []
    for s in A:
        c = Counter(name(json.loads(k)[i]) for k in A[s].get(t, []) if k); row.append((s, c.most_common(4)))
    truth = name(F[t][i]); m = {s: (r[0][0] if r else None) for s, r in row}
    for s in m: score[s, m[s] == truth] += 1
    th = Counter(name(json.loads(k)[i]) for s in ("q3", "q35") if s in A for k in A[s].get(t, []) if k); th = th.most_common(1)[0][0] if th else None
    if th and m["c7"] != th: dis["7B right" if m["c7"] == truth else "thinking right" if th == truth else "both wrong"] += 1
    print(f"  {t[5:]} {S.test[t]['entry_point']}: truth {truth} | " + " | ".join(f"{s} {dict(r)}" for s, r in row))
print("  majority value right:", {s: f"{score[s, True]}/{score[s, True] + score[s, False]}" for s in A}, "| 7B and thinking disagree:", dict(dis))
# (B) fixed words: the same word apart from the letter case
print("\n(B) fixed words"); sc = Counter()
for t in ids:
    q = re.findall(r"'([A-Za-z][^']*)'", d(t))
    if not q or not all(isinstance(v, str) for v in F[t]): continue
    out = {}
    for s in A:
        c = Counter()
        for k in A[s].get(t, []):
            if not k: continue
            for v, w in zip(json.loads(k), F[t]):
                if isinstance(v, str) and v.lower() == w.lower(): c["same" if v == w else v + "<>" + w] += 1
                else: c["bool" if isinstance(v, bool) else "other word" if isinstance(v, str) else "other"] += 1
        out[s] = c.most_common(3)
    print(f"  {t[5:]} {S.test[t]['entry_point']} truth {sorted(set(F[t]))[:3]} | " + " | ".join(f"{s} {dict(c)}" for s, c in out.items()))
# (C) 7B majority against the thinking majority
if len(A) == 3:
    print("\n(C) 7B majority differs from the majority of the two thinking models"); tab = Counter()
    for t in ids:
        a, n = top(t, "c7"); c = Counter(KK(k) for s in ("q3", "q35") for k in A[s].get(t, []) if k); b, m = c.most_common(1)[0] if c else (None, 0)
        if a is None or b is None or a == b: continue
        L = T.K(F[t]); r = "7B right" if a == L else "thinking right" if b == L else "both wrong"
        tab[r] += 1; tab[r, "7B >= 24/40" if n >= 24 else "7B < 24/40"] += 1; tab[r, "thinking 7-8/8" if m >= 7 else "thinking <= 6/8"] += 1
        if SHOW and r != "both wrong": print(f"  {t[5:]} {r} [7B {n}/40, thinking {m}/8] {d(t)[:140]}\n       7B {a[:110]}\n       th {b[:110]}")
    for k, v in sorted(tab.items(), key=str): print("  ", k, v)
