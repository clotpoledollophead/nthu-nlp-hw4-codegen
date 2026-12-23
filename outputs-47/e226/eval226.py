"""E226: picks with more help (W, K, KW) against the earlier picks (kb) on exactly the same questions, real answers. Rule (written before any result): on the original descriptions a kind must
have at least 12 more right picks of 288 than kb; the best one then goes to the reworded set and into the learned vote of E222 in the place of kb's picks. Usage: eval226.py orig|style|known. Written with Claude."""
import re, sys
from prep226 import *
from collections import Counter
s = sys.argv[1]; F = {"orig": ("../e221/kb_q35.jsonl", "o_{}_q35.jsonl"), "style": ("../e214/vb_q35.jsonl", "s_{}_q35.jsonl"), "known": ("../e214/kb_q35.jsonl", "k_{}_q35.jsonl")}[s]
R = REFS if s == "orig" else {t: V.K(v) for t, v in V.ref.items()} if s == "style" else {t: V.K(V.V85[t]) for t in KNOWN}; opt = json.load(open(H / (Q[s] + ".options.json"))); W = {}
M = {"orig": json.load(open(O / "e221/pool221.json")), "style": V.VAL, "known": V.TEST}[s]; base = {t: V.K(V.answer(M[t])) for t in opt}; can = {t for t, q in opt.items() if R[t] in map(V.K, q["options"])}
for kind in ("kb", "W", "K", "KW"):
    p = H / (F[0] if kind == "kb" else F[1].format(kind))
    if not p.exists(): continue
    D, cut, n, none = {t: Counter() for t in opt}, 0, 0, 0
    for r in map(json.loads, open(p)):
        _, t, k = r["id"].split("|"); n += 1; cut += sum(r["cut"]); m = re.findall(r"answer\W{0,6}\s*(?:option\s*)?\W{0,3}([A-F])\b", r["texts"][0], re.I); o = opt[t]["orders"][int(k)]
        if m and "ABCDEF".index(m[-1].upper()) < len(o): D[t][V.K(opt[t]["options"][o["ABCDEF".index(m[-1].upper())]])] += 1
        else: none += 1
    W[kind] = D; top = {t: max(D[t], key=lambda x: (D[t][x], x == base[t])) for t in D if D[t]}; good = sum(D[t][R[t]] for t in D); d = good - sum(W["kb"][t][R[t]] for t in opt) if "kb" in W else 0
    print(f"{s} {kind:2s}: right picks {good} of {n} ({good / max(n, 1):.0%}{f', {d:+d} against kb' if kind != 'kb' else ''}), most picked = right in {sum(top.get(t) == R[t] for t in can)} of {len(can)} tasks with a right option (vote: {sum(base[t] == R[t] for t in can)}); thinking cut {cut}, unreadable {none}", "PASSES" if kind != "kb" and s == "orig" and n == 288 and d >= 12 else "")
    for need in (3, 4):
        ch = {t: x for t, x in top.items() if D[t][x] >= need and x != base[t]}; print(f"     vote, unless {need} of 4 pick another result: +{sum(x == R[t] for t, x in ch.items())} -{sum(base[t] == R[t] for t in ch)}")
