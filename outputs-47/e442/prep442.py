"""E442: evidence PX for the exact descriptions and the new results, by the rules written before any output (EXPERIMENTS.md, 12-26 17:37 and 17:49). Reads the shares (and programs) of the forms after solved tasks with an exact description: Coder-7B header, page, middle (and names); Qwen3.5-9B header35; Qwen3-8B header3.
1. PX = mean of plain, header, page, middle; PX3 = mean of PX, header35, header3; each one takes the place of the plain evidence of the exact descriptions (labelled tasks in exact wording, reading list, how many test answers change).
2. New results: at least a tenth in Coder-7B's mean of three forms, in header35 or in header3, and never compared in version 101. Go on only if at least one of the labelled tasks that version 101 gets wrong gets its right result; then new442.json is written for src442.py.
Usage: prep442.py -> exit code 0 = go on, 3 = no new right result, 4 = shares missing. Generative AI usage: written with help from Claude."""
import csv, json, math, os, sys
H5 = os.path.dirname(os.path.abspath(__file__)); O5 = os.path.dirname(H5); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{O5}/v89nb"); csv.field_size_limit(10**9)
from score89 import *
F5 = os.environ.get("SHARES_DIR", H5); load = lambda f: json.load(open(f"{F5}/{f}")) if os.path.exists(f"{F5}/{f}") else None
SH = {n: load(f"shares_{n}.json") for n in ("header", "page", "middle", "header35", "header3", "names")}; PR = {n: load(f"programs_{n}.json") for n in SH}; print("forms:", {n: s and len(s) for n, s in SH.items()})
if any(SH[n] is None for n in ("header", "page", "middle", "header35", "header3")): sys.exit(4)
SEVEN = ("header", "page", "middle"); K = "J P R T G".split(); D = L["style"]; NOW = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(f"{O5}/submission-v101.csv"))}
key_ = lambda v: V.K(json.loads(v)); d = lambda n, m, t, c: SH[n].get(f"{m}|{t}", {}).get(key_(c["new"]), 0) - SH[n].get(f"{m}|{t}", {}).get(key_(c["old"]), 0)
def px(m, t, c, three): p = (c["plain"] + sum(d(n, m, t, c) for n in SEVEN)) / 4; return (p + d("header35", m, t, c) + d("header3", m, t, c)) / 3 if three else p
base = {m: {k: c["plain"] for k, c in C[m].items()} for m in ("test", "style")}; wrong_now = None
def put(f):
    for m in base:
        for k, c in C[m].items():
            if not c["own"]: c["plain"] = f(m, k.split("|")[0], c, base[m][k])
def state(name):
    A, now = exact(K); a, b = labelled("style", K); print(f"{name:12} labelled exact {len(b)} of {len(D)}, reading list {len(now)} of {len(READ)}, exact test answers replaced {len(A)}", flush=True); return A, now, b
A0, r0, s0 = state("version 101"); wrong_now = sorted(set(D) - s0, key=lambda t: int(t[5:]))
for name, three in (("PX", False), ("PX3", True)):
    put(lambda m, t, c, p: px(m, t, {**c, "plain": p}, three)); A, r, s = state(name); up, down = s - s0, s0 - s; ch = {t for t in set(A) | set(A0) if V.K(A.get(t, old[t])) != V.K(A0.get(t, old[t]))}
    ok = len(up) - len(down) >= 1 and len(down) <= 1 and len(r) >= len(r0); print(f"   {name}: labelled better {short(up)}, worse {short(down)}; reading list worse {short(r0 - r)}; {len(ch)} test answers differ from version 101 ->", "PASSED, look at the test: " + short(ch) if ok else "failed")
put(lambda m, t, c, p: p)
def auc(a, b): return sum((x > y) + (x == y) / 2 for x in a for y in b) / (len(a) * len(b)) if a and b else float("nan")
for n in ["plain"] + [n for n in SH if SH[n] and n != "names"]:
    R, W = [], []
    for k, c in C["style"].items():
        t = k.split("|")[0]; ref = V.K(D[t]["ref"]); x = c["plain"] if n == "plain" else d(n, "style", t, c)
        if (key_(c["new"]) == ref) != (key_(c["old"]) == ref): (R if key_(c["new"]) == ref else W).append(x)
    print(f"   separation on the labelled comparisons, {n}: {auc(R, W):.3f} ({len(R)}/{len(W)})")
NEW, hit, lost = {}, [], 0
for i in SH["header"]:
    m, t = i.split("|"); ans = key_(json.dumps(D[t]["answer"])) if m == "style" else V.K(old[t]); seen = {key_(c["new"]) for k, c in C[m].items() if k.split("|")[0] == t} | {ans}; seven = {}
    for n in SEVEN:
        for r, s in SH[n].get(i, {}).items(): seven[r] = seven.get(r, 0) + s / 3
    best = {}
    for g in (seven, SH["header35"].get(i, {}), SH["header3"].get(i, {})):
        for r, s in g.items():
            if s >= 0.1 and r not in seen: best[r] = max(best.get(r, 0), s)
    top = sorted(best, key=lambda r: -best[r])[:3]; P = [[c for n in ("header", "page", "middle", "header35", "header3") for c in PR[n].get(i, {}).get(r, [])][:6] for r in top]; NEW[i] = {"groups": [SH[n].get(i, {}) for n in SEVEN], "new": [p for p in P if p], "shares": {r[:200]: round(best[r], 3) for r in top}}
    if m == "style" and top:
        ref = V.K(D[t]["ref"]); hit += [(t, round(best[ref], 2))] if ref in top and t in wrong_now else []; lost += ref not in top
print("new results:", {m: (sum(bool(x["new"]) for i, x in NEW.items() if i.startswith(m)), sum(len(x["new"]) for i, x in NEW.items() if i.startswith(m))) for m in ("style", "test")}, "(tasks, results) | labelled tasks that version 101 gets wrong:", short(wrong_now), "| the right result is among the new ones:", hit or "never", "| labelled tasks with new results, none of them right:", lost)
any_ = {t: max([SH[n].get(f"style|{t}", {}).get(V.K(D[t]["ref"]), 0) for n in SH if SH[n]] or [0]) for t in wrong_now}; print("highest share of the right result in any form:", {t[5:]: round(x, 2) for t, x in any_.items()})
json.dump(NEW, open(f"{F5}/new442.json", "w")); print("->", "go on with the comparisons" if hit else "stop: no new right result"); sys.exit(0 if hit else 3)
