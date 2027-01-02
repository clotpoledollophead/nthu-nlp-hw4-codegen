"""E209 analysis: zero-shot against prompts with the course's exact descriptions of similar exercises, on V (vague titles), L (labelled, original wording) and T (contested test
tasks). show209.py [verbose]. The rule was fixed at 12:00, before any result. Written with Claude."""
import csv, json, re, sys
from collections import Counter
from pathlib import Path
import style79 as S, try73 as T
csv.field_size_limit(10**9); J = lambda p: json.load(open(p)) if Path(p).exists() else {}
def KK(k):
    try: return T.K(json.loads(k))
    except OverflowError: return k  # a wrong program returned an integer that is too large for a float
E = Path("../e209"); a7, a3, a35 = (J(E / f"{x}.json") for x in ("a7", "a3", "a35")); Z7, Z3, Z35 = (J(f"../v83/{x}.json") for x in ("c7", "q3", "q35")); PT = J("../v77/pool_test.json")
F = {r["task_id"]: T.K(json.loads(r["outputs"])) for r in csv.DictReader(open("../submission-v80.csv"))}; REF = {t: T.K(v) for t, v in J(E / "ref.json").items()}; VERB = len(sys.argv) > 1
def top(ks):
    c = Counter(KK(k) for k in ks if k and not T.none(k)) or Counter(KK(k) for k in ks if k); return (*c.most_common(1)[0], sum(c.values())) if c else (None, 0, 0)
def compare(name, ids, zero, new, truth):
    n = Counter(); ch = []
    for t in ids:
        z, w = top(zero(t)), top(new(t)); r, s = z[0] == truth(t), w[0] == truth(t); n["zero"] += r; n["with"] += s; n["n"] += 1
        if z[0] != w[0]: n["better" if s and not r else "worse" if r and not s else "both wrong"] += 1; ch.append((t, "better" if s and not r else "worse" if r and not s else "-", z, w))
    print(f"{name}: {n['n']} tasks | right without examples {n['zero']}, with {n['with']} | where they differ: better {n['better']}, worse {n['worse']}, both wrong {n['both wrong']}")
    if VERB: [print("    ", c, t, "|", str(z[0])[:70], z[1:], "->", str(w[0])[:70], w[1:]) for t, c, z, w in ch if c != "-"]
V7 = [i[3:] for i in a7 if i.startswith("V1|") and i[3:] in Z7 and i[3:] in F]; compare("V 7B", V7, lambda t: Z7[t], lambda t: a7["V1|" + t], F.get)
for n, a, z in (("Qwen3-8B", a3, Z3), ("Qwen3.5-9B", a35, Z35)): compare(f"V {n}", [i[3:] for i in a if i.startswith("V1|") and i[3:] in z], lambda t: z[t], lambda t: a["V1|" + t], F.get)
B = [i[3:] for i in a3 if i.startswith("V1|") and i in a35 and i[3:] in Z3 and i[3:] in Z35]; compare("V both thinking models (rule 1)", B, lambda t: Z3[t] + Z35[t], lambda t: a3["V1|" + t] + a35["V1|" + t], F.get)
compare("L 7B", [i[3:] for i in a7 if i.startswith("L1|") and i[3:] in REF], lambda t: a7["L0|" + t], lambda t: a7["L1|" + t], REF.get)
dev = lambda t, s: [k for k, *_ in PT[t][s]] if t in PT else []
z3 = lambda t: a3.get("L0|" + t) or dev(t, "q3raw"); z35 = lambda t: a35.get("L0|" + t) or dev(t, "q35"); LT = [i[3:] for i in a3 if i.startswith("L1|") and i in a35 and i[3:] in REF and z3(i[3:]) and z35(i[3:])]
if LT:
    compare("L both thinking models", LT, lambda t: z3(t) + z35(t), lambda t: a3["L1|" + t] + a35["L1|" + t], REF.get); n = Counter()
    for t in LT:
        e = {"c7": [[k, False, False] for k in a7["L0|" + t] * 2], "q3": [[k, False, False] for k in z3(t)], "q35": [[k, False, False] for k in z35(t)]}; v = T.base76(e)[0]; v = KK(v) if v else None; w = top(a3["L1|" + t] + a35["L1|" + t]); x = w[0] if w[1] >= 6 else v
        n["vote right"] += v == REF[t]; n["with the rule"] += x == REF[t]
        if x != v: n["better" if x == REF[t] else "worse" if v == REF[t] else "both wrong"] += 1; print("     ", t, "better" if x == REF[t] else "worse" if v == REF[t] else "both wrong", "|", str(v)[:80], "->", str(x)[:80], w[1:])
    print("L rule 2 (replace when 6 of 8 agree):", dict(n), "of", len(LT))
print("T: contested test tasks")
for i in [i for i in a7 if i.startswith("T1|")]:
    t = i[3:]; w = top(a3.get(i, []) + a35.get(i, [])); s = top(a7[i])
    if (w[0] and w[0] != F[t]) or VERB: print(f"   {t} {'CHANGE' if w[1] >= 6 and w[0] != F[t] else ''} V80 {F[t][:80]} | thinking with examples {w[1]}/{w[2]} {str(w[0])[:80]} | 7B {s[1]}/{s[2]} {str(s[0])[:60]}")
def want(x):  # the special value that the exact description names (as in conv83.py)
    return [None] if re.search(r"\bor None\b|otherwise None", x) else ["-1"] if "the string '-1'" in x else [-1] if re.search(r"\bor -1\b", x) else [False] if "or False" in x else ["\0"] if "null character" in x else []
n = Counter()
for t in F:
    d = " ".join(S.D(S.test[t]).split()); o = json.loads(F[t]); B = [i for i, v in enumerate(o) if any(v == w and type(v) in (type(w), float if type(w) is int else type(w)) for w in want(d))]
    if not B or (want(d) == [False] and all(isinstance(y, bool) for y in o)): continue
    i = B[0] if t != "MBPP/443" else len(o) - 1; row = {}
    for s, z, a in (("7B", Z7, a7), ("Q3", Z3, a3), ("Q3.5", Z35, a35)):
        for lab, ks in (("0", z.get(t, [])), ("+", a.get("V1|" + t, []))):
            c = Counter(json.dumps(json.loads(KK(k))[i])[:12] for k in ks if k); row[s + lab] = c.most_common(1)[0][0] if c else "-"; n[s + lab] += bool(c) and row[s + lab] == json.dumps(T.canon(o[i]))[:12]
    n["tasks"] += 1; print("   not found", t[5:], S.test[t]["entry_point"], "truth", json.dumps(o[i]), row)
print("   right value for 'not found' (0 = without, + = with examples):", dict(n))
