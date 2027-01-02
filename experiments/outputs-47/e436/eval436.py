"""E436/E437: scores solved tasks of the same style (same_header, same_page) and the Chinese page (zh_header, zh_page) by the rules written before the outputs (EXPERIMENTS.md, 12-26 10:47). Every group counts like three forms: P = (6 x six old forms + 3 x mean of E426 + 3 x mean of the new group) / 12.
Separation of P + J on the labelled tasks (without the rule tasks) and on the practice set, against P9 (E426); passed = mean at least +0.01 and neither set below -0.01. Writes comp files for choose369.py (tags _bP9s, _bP9z, _bP9sz) also for the test, but shows nothing of the test.
Generative AI usage: written with help from Claude."""
import json, os, sys
H0 = os.path.dirname(os.path.abspath(__file__)); O0 = os.path.dirname(H0); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{O0}/v89nb")
from score89 import BE, V, signal, lo, SAME
LAB0 = json.load(open(f"{O0}/v89nb/cache/lab89.json")); OWN0 = json.load(open(f"{O0}/v89nb/own89.json")); DOUBT = {f"MBPP/{x}" for x in "143 159 452 857 838".split()}; KEEP0 = set(json.load(open(f"{O0}/e308/kept308_form.json"))) - DOUBT
K0 = lambda v: V.K(json.loads(v) if isinstance(v, str) else v); has = lambda f: os.path.exists(f"{O0}/{f}")
FILES = {**{f"near_{f}": f"e426/shares_{f}.json" for f in ("header", "page", "middle")}, **{f"same_{f}": f"e436/shares_same_{f}.json" for f in ("header", "page")}, **{f"zh_{f}": f"e437/shares_zh_{f}.json" for f in ("header", "page")}}
SH = {n: json.load(open(f"{O0}/{f}")) for n, f in FILES.items() if has(f)}; print("forms:", " ".join(SH), "| not there yet:", " ".join(n for n in FILES if n not in SH))
CP = {}
for m, tags in (("test", ("_n1", "_v101")), ("orig", ("_n1", "_v101")), ("short2", ("_n1", "_ek"))):
    tag = next(t for t in tags if has(f"v89nb/cache/comp_{m}{t}.json")); D = json.load(open(f"{O0}/v89nb/cache/comp_{m}{tag}.json")); old = json.load(open(f"{O0}/v89nb/cache/comp_{m}{tags[1]}.json")); same = {(k.split("|")[0], c["new"]): c for k, c in old.items()}
    CP[m] = {k: {**c, "six": same[k.split("|")[0], c["new"]]["plain"] if (k.split("|")[0], c["new"]) in same else None} for k, c in D.items() if (m != "short2" or k.split("|")[0] in KEEP0) and (m != "test" or OWN0[k.split("|")[0]])}; print(m, tag, len(CP[m]), "comparisons, new ones", sum(c["six"] is None for c in CP[m].values()))
def gap(n, m, c, t): s = SH[n].get(f"{m}|{t}"); return None if s is None else s.get(K0(c["new"]), 0) - s.get(K0(c["old"]), 0)
def auc(a, b): return sum((x > y) + (x == y) / 2 for x in a for y in b) / (len(a) * len(b)) if a and b else float("nan")
def separation(value):
    out = []
    for m in ("orig", "short2"):
        R, W = [], []
        for k, c in CP[m].items():
            t = k.split("|")[0]; x = value(m, k, c)
            if x is None or c["six"] is None or m == "orig" and t in BE: continue
            ref = K0(LAB0[m][t]["ref"]); n, o = K0(c["new"]) == ref, K0(c["old"]) == ref
            if n != o: (R if n else W).append((x, lo(x) + SAME * lo(signal(c, "J") or 0)))
        out.append((auc([r[0] for r in R], [r[0] for r in W]), auc([r[1] for r in R], [r[1] for r in W]), len(R), len(W)))
    return out
def groups(*G):
    def value(m, k, c):
        if c["six"] is None: return None
        total, n = 6 * c["six"], 6
        for names in G:
            g = [gap(x, m, c, k.split("|")[0]) for x in names]
            if None in g: return None
            total += 3 * sum(g) / len(g); n += 3
        return total / n
    return value
NEAR = ("near_header", "near_page", "near_middle"); SAMEH = ("same_header", "same_page"); ZH = ("zh_header", "zh_page")
line = lambda name, s: print(f"{name:34}", " | ".join(f"{w}: alone {a:.3f}, with J {b:.3f} ({r}/{x})" for w, (a, b, r, x) in zip(("labelled", "practice"), s)))
line("P6 (version 101)", separation(groups())); base = separation(groups(NEAR)); line("P9 (E426)", base)
for n in SH: line(f"  only {n}", separation(lambda m, k, c, n=n: gap(n, m, c, k.split("|")[0])))
passed = []
for name, G, tag in (("P9 + same style (E436)", (NEAR, SAMEH), "_bP9s"), ("P9 + Chinese (E437)", (NEAR, ZH), "_bP9z"), ("P9 + both", (NEAR, SAMEH, ZH), "_bP9sz")):
    if not all(n in SH for g in G for n in g): print(f"{name}: waiting for", " ".join(n for g in G for n in g if n not in SH)); continue
    s = separation(groups(*G)); d = [s[i][1] - base[i][1] for i in (0, 1)]; ok = sum(d) / 2 >= 0.01 and min(d) >= -0.01; line(name, s); print(f"      against P9 + J: labelled {d[0]:+.3f}, practice {d[1]:+.3f}, mean {sum(d) / 2:+.3f} ->", "PASSED the first condition" if ok else "failed the first condition"); passed.append((name, ok))
    for m in CP: v = groups(*G); json.dump({k: {**c, "plain": x} for k, c in CP[m].items() if (x := v(m, k, c)) is not None}, open(f"{O0}/v89nb/cache/comp_{m}{tag}.json", "w"))
