"""E253: what do Coder-7B's programs with notes do inside V87's vote? They replace the 40 normal programs, or join them (each with half weight). Reading list and labelled tasks. Written with Claude."""
import os, sys; sys.argv = [sys.argv[0], "none"]; sys.path[:0] = ["../e252", "../e251", "../e216", "../e213"]
from notes253 import *
D = json.load(open(H3 / "outs253.json")); S = {}
for k, o in D.items(): n, tag, t, j = k.split("|"); S.setdefault(n, {}).setdefault(tag, {}).setdefault(t, []).extend(o)
KEY3 = {**json.load(open(O / "e248/key248.json")), **json.load(open(O / "e248/key248b.json"))}; VD = {**json.load(open(O / "e248/verdict248.json")), **json.load(open(O / "e248/verdict248b.json"))}; TB = json.load(open(O / "e214/tb.jsonl.options.json"))
FIT = {t: {V.K(TB[t]["options"][KEY3[t][j - 1]]) for j in VD[t[5:]]} for t in KEY3}; FIT = {t: s for t, s in FIT.items() if s}
pool = lambda tag, t: POOL[t] if tag == "orig" else V.VAL[t] if tag == "style" else V.TEST[t]; good = lambda tag, t, o: V.K(o) in FIT[t] if tag == "test" else V.K(o) == V.K(REF2[t]); num = lambda L: " ".join(sorted((t[5:] for t in L), key=int)) or "-"
for n in S:
    for tag, X in S[n].items():
        ids = [t for t in X if (t in FIT if tag == "test" else t not in SHOWN)]; base = {t for t in ids if good(tag, t, V.answer(pool(tag, t)))}
        for name, f in (("replace", lambda t: X[t]), ("both, half weight each", lambda t: X[t][::2] + pool(tag, t)["c7"][::2])):
            new = {t for t in ids if good(tag, t, V.answer({**pool(tag, t), "c7": f(t)}))}; print(f"{n:6s} {'reading list' if tag == 'test' else tag:12s} {name:24s} V87's vote {len(base)} -> {len(new)} of {len(ids)}: better {num(new - base)} | worse {num(base - new)}")
