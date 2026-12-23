"""E221: a model's choices between the different results, scored on real answers (train/dev tasks, original descriptions). Rules: take the most chosen result; or keep the vote unless at least k choices
agree on another result; or add the choices to the votes. Usage: choice221.py QUESTIONS.jsonl ANSWERS.jsonl [ANSWERS.jsonl]. Written with Claude."""
import re, sys
sys.path.insert(0, "../e213"); import json; from pathlib import Path; import schemes213 as V; from collections import Counter
E = Path(__file__).resolve().parent; P = json.load(open(E / "pool221.json")); un = lambda k: json.loads(k) if isinstance(k, str) and k else (k or []); REFS = {t: V.K(un(v)) for t, v in json.load(open(E.parent / "e209/ref.json")).items()}
q = json.load(open(sys.argv[1] + ".options.json")); D = {t: Counter() for t in q}; none = cut = 0
for p in sys.argv[2:]:
    for r in map(json.loads, open(p)):
        _, t, k = r["id"].split("|"); cut += sum(r["cut"]); m = re.findall(r"answer\W{0,6}\s*(?:option\s*)?\W{0,3}([A-F])\b", r["texts"][0], re.I); o = q[t]["orders"][int(k)]
        if m and "ABCDEF".index(m[-1].upper()) < len(o): D[t][V.K(q[t]["options"][o["ABCDEF".index(m[-1].upper())]])] += 1
        else: none += 1
w = {t: Counter() for t in q}
for t in q:
    for n, x in (("c7", 1), ("q3", 10), ("q35", 10)):
        for o in P[t][n]:
            if o and not V.none(o): w[t][V.K(o)] += x
base = {t: V.K(V.answer(P[t])) for t in P}; right = lambda a: sum(a.get(t, base[t]) == REFS[t] for t in P); show = lambda a: f"{right(a)} (+{' '.join(t[5:] for t in a if a[t] == REFS[t] != base[t]) or '-'} | -{' '.join(t[5:] for t in a if base[t] == REFS[t] != a[t]) or '-'})"
top = {t: max(D[t], key=lambda k: (D[t][k], w[t][k])) for t in q if D[t]}; total = sum(sum(c.values()) for c in D.values()); good = sum(D[t][REFS[t]] for t in q); can = [t for t in q if any(V.K(o) == REFS[t] for o in q[t]["options"])]
print(f"{len(q)} tasks, {total} choices, {none} unreadable, reasoning cut {cut}; right choices {good} ({good / max(total, 1):.0%}); a right result is among the options in {len(can)} tasks, most chosen = right in {sum(top.get(t) == REFS[t] for t in can)}, vote right in {sum(base[t] == REFS[t] for t in can)}")
print("vote now", right({})); print("most chosen result", show(top)); n = 4 * (len(sys.argv) - 2)
for k in range(n // 2 + 1, n + 1): print(f"vote, unless at least {k} of {n} choose another result:", show({t: top[t] for t in top if D[t][top[t]] >= k}))
for x in (5, 10, 15, 20): print(f"choices as votes x{x}:", show({t: max(w[t] | Counter(), key=lambda k: (w[t][k] + x * D[t][k], w[t][k])) for t in q if w[t]}))
