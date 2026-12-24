"""E371, first look: do Coder-7B's usual programs for the SHORT sentence of a task tell something about a PRECISE description? The reference program of a rewritten task is still the author's, so the habit of the author may show
in the plain completions of the short sentence. Style set (labelled tasks, rewritten precisely): the short sentence is the original one. Test: the short sentence was written by Qwen3.5-9B (E308), so the test is the harder case.
M = share of the other result minus share of the present answer among the 40 plain completions of the short sentence. Prints the separation of M beside the present evidence and what the decision J P R T (weights G) would become with M.
Usage: TAG=_nmwtl mem371.py. Written with Claude (my readings only compare whole methods)."""
import json, math, os, re, sys
from collections import Counter, defaultdict
os.environ.setdefault("TAG", "_nmwtl"); sys.argv = ["x"]; O = "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47"; sys.path.insert(0, f"{O}/v89nb")
from score89 import *
sys.path[:0] = [f"{O}/{x}" for x in ("e241", "e213", "e221", "e216")]; cwd = os.getcwd(); os.chdir(f"{O}/e244"); from common213 import ROW, g; from imports241 import add_imports; os.chdir(cwd)
cut = lambda x: add_imports(re.split(r"\n(?:# (?:Task|Function|Call):|```)", x)[0].strip("\n"))
plain = {}
for r in map(json.loads, open(f"{O}/e233/raw_7b.jsonl")):
    a = r["id"].split("|")[-2:]
    if a[0] == "orig": plain["style", a[1]] = [cut(x) for x in r["texts"]]
own = json.load(open(f"{O}/v89nb/own89.json")); name = defaultdict(list)
for t in own:
    if not own[t]: name[ROW[t]["entry_point"]].append(t)
miss = 0
for r in map(json.loads, open(f"{O}/v89nb/store/plain@_x.jsonl")):
    f = Counter(x for s in r["texts"] for x in set(re.findall(r"^def (\w+)\(", s, re.M))).most_common(3); hit = [t for x, _ in f for t in name.get(x, [])][:1]
    if hit and ("test", hit[0]) not in plain: plain["test", hit[0]] = [cut(x) for x in r["texts"]]
    else: miss += 1
print(len([1 for m, t in plain if m == "test"]), "test tasks with plain completions of the shortened sentence,", miss, "without a match")
jobs = sorted({(t, c) for (m, t), X in plain.items() for c in X}); outs = list(g["sandbox_pool"].map(lambda j: g["collect_outputs"](ROW[j[0]], j[1]) if j[1] else None, jobs))
def key(o):
    try: return V.K(o) if o and not V.none(o) else None
    except (OverflowError, ValueError): return None
K = {j: key(o) for j, o in zip(jobs, outs)}; SH = {(m, t): {k: n / len(X) for k, n in Counter(K[t, c] for c in X).items() if k} for (m, t), X in plain.items()}
json.dump({f"{m}|{t}": s for (m, t), s in SH.items()}, open(f"{O}/e371/shares371.json", "w"))
for m, D in C.items():
    for k, c in D.items():
        t = k.split("|")[0]
        if c["own"] or (m, t) not in SH: continue
        c["mem"] = SH[m, t].get(V.K(json.loads(c["new"])), 0) - SH[m, t].get(V.K(json.loads(c["old"])), 0)
import score89 as S
old_signal = S.signal; S.signal = lambda c, k: c.get("mem") if k == "M" else old_signal(c, k); signal = S.signal
def sep(m, k, only=None):
    a, b = [], []; r = {t: V.K(x["ref"]) for t, x in L[m].items()} if m != "test" else None
    for key_, c in C[m].items():
        t = key_.split("|")[0]
        if c["own"] or (s := signal(c, k)) is None or c.get("mem") is None: continue
        n, o = json.loads(c["new"]), json.loads(c["old"])
        if m == "test":
            if t not in READ: continue
            x, y = c["new"] in OK[t] or V.K(n) in OK[t], c["old"] in OK[t] or V.K(o) in OK[t]
        else: x, y = V.K(n) == r[t], V.K(o) == r[t]
        if x and not y: a.append(s)
        elif y and not x: b.append(s)
    return f"{sum((x > y) + (x == y) / 2 for x in a for y in b) / (len(a) * len(b)):.3f} ({len(a)}/{len(b)})" if a and b else "-"
for m in ("style", "test"): print(m, {k: sep(m, k) for k in ("J", "P", "R", "T", "M")})
for kinds in ("J P R T U G", "J P R T U G M", "J R T U G M", "J R T U G"):
    A, now = S.exact(kinds.split()); a, b = S.labelled("style", kinds.split()); print(f"{kinds:12}: style {len(b)} of 128, reading list {len(now)} of 170, not in V94's list: + {S.short(b - BASE_S) if 'BASE_S' in globals() else ''} | - {S.short(BASE_S - b) if 'BASE_S' in globals() else ''} ; reading + {S.short(now - BASE_R) if 'BASE_R' in globals() else ''} | - {S.short(BASE_R - now) if 'BASE_R' in globals() else ''}")
    if "BASE_S" not in globals(): BASE_S, BASE_R = b, now
r = {t: V.K(x["ref"]) for t, x in L["style"].items()}; print("tasks of the style set that are wrong now, share of the right result / of the most frequent one in the plain completions of the original sentence:")
for t in sorted(set(L["style"]) - BASE_S, key=lambda x: int(x.split("/")[1])): s = SH.get(("style", t), {}); print("  ", t, f"{s.get(r[t], 0):.2f} / {max(s.values(), default=0):.2f}")
