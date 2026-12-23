"""E250: scores the checklists. Score of a result = share of YES over the questions of a checklist, averaged over all checklists of all given files. V87's answer is replaced by the best other result if that scores
at least D higher. D = 0.2 was fixed before any result (12-23 22:09); 0.1 and 0.3 are only shown. Passes: test reading (E248) at least +4 with worse <= better / 3, and labelled style tasks >= 114.
Usage: eval250.py ANSWERS.jsonl [ANSWERS.jsonl ...]. Written with Claude."""
import os, sys; F0 = [os.path.abspath(p) for p in sys.argv[1:]]; sys.argv = sys.argv[:1]; H0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H0, "../e248")); from eval248 import *
import re
OPT = {**json.load(open(f"{H0}/test.options.json")), **json.load(open(f"{H0}/style.options.json"))}; REF0 = {t: V.K(json.loads(v) if isinstance(v, str) else v) for t, v in json.load(open(f"{O8}/e209/ref.json")).items()}
def share(x): a = [m[-1].upper() for l in x.splitlines() if re.match(r"\s*\**\d+", l) and (m := re.findall(r"\b(yes|no)\b", l, re.I))]; return a.count("YES") / len(a) if a else None
S0 = {}
for p in F0:
    n = os.path.basename(p)[:-6]; q = []
    for r in map(json.loads, open(p)):
        L = [[share(x) for x in one] for one in r["answers"]]; q += [len(re.findall(r"(?m)^\s*\**\d+", l)) for l in r["lists"]]; S0.setdefault(r["id"], []).extend(one for one in L if None not in one)
        S0.setdefault((n, r["id"]), []).extend(one for one in L if None not in one)
    print(n, "checklists", len(q), "questions on average", round(sum(q) / max(len(q), 1), 1))
def score(k): L = S0.get(k, []); return [sum(x) / len(x) for x in zip(*L)] if L else None
def now(i): s, t = i.split("|"); return read87[t] if s == "test" else V.answer(V.VAL[t])
read87 = read(f"{O8}/submission-v87.csv"); num0 = lambda L: " ".join(sorted((t[5:] for t in L), key=int)) or "-"
def right0(i, o): s, t = i.split("|"); return o is not None and (V.K(o) in OK[t] if s == "test" else V.K(o) == REF0[t])
def part(prefix, keyf, name):
    ids = [i for i in OPT if i.startswith(prefix) and score(keyf(i)) and (prefix == "style" or OK[i.split("|")[1]])]; good = tot = 0
    for i in ids:
        sc, a = score(keyf(i)), now(i); r = [sc[j] for j, o in enumerate(OPT[i]) if right0(i, o)]; w = [sc[j] for j, o in enumerate(OPT[i]) if not right0(i, o)]
        if r and w: tot += len(w); good += sum((max(r) > x) + .5 * (max(r) == x) for x in w)
    print(f"{name} | {prefix}: {len(ids)} tasks, a right result scores higher than a wrong one in {100 * good / max(tot, 1):.0f}% of the comparisons"); out = {}
    for D in (0.1, 0.2, 0.3):
        ch = {}
        for i in ids:
            sc, a = score(keyf(i)), now(i); mine = max([sc[j] for j, o in enumerate(OPT[i]) if V.K(o) == V.K(a)], default=0.0); j = max(range(len(sc)), key=lambda j: sc[j])
            if V.K(OPT[i][j]) != V.K(a) and sc[j] >= mine + D: ch[i] = OPT[i][j]
        up = [i for i in ch if right0(i, ch[i]) and not right0(i, now(i))]; dn = [i for i in ch if right0(i, now(i)) and not right0(i, ch[i])]; out[D] = {i.split("|")[1]: o for i, o in ch.items()}; print(f"   difference >= {D}: {len(ch)} changes, better {num0(i.split('|')[1] for i in up)} | worse {num0(i.split('|')[1] for i in dn)} | net {len(up) - len(dn):+d}")
    return out
names = [os.path.basename(p)[:-6] for p in F0]
for n in names:
    for s in ("test", "style"): part(s, lambda i, n=n: (n, i), n)
if len(names) > 1:
    for s in ("test", "style"): c = part(s, lambda i: i, "all files together"); s == "test" and json.dump({str(k): v for k, v in c.items()}, open(f"{H0}/changes250.json", "w"))
K0 = [i for i in OPT if i.startswith("test|") and OK[i.split("|")[1]] and not right0(i, now(i))]
for i in K0: sc = score(i); print(i.split("/")[1], "V87's result", [round(sc[j], 2) for j, o in enumerate(OPT[i]) if V.K(o) == V.K(now(i))], "right", [round(sc[j], 2) for j, o in enumerate(OPT[i]) if right0(i, o)], "others", [round(sc[j], 2) for j, o in enumerate(OPT[i]) if not right0(i, o) and V.K(o) != V.K(now(i))]) if sc else None
