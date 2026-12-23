"""E220: every different result was judged on its own (right / wrong, n answers each). Takes the result with the most "right" verdicts (tie: the one with more votes from the programs) and compares
with V85's answer (known: proxy, not a gold label) or the label (val). Also how often wanted and other results are accepted. Usage: eval220.py known|val QUESTIONS.jsonl ANSWERS.jsonl [ANSWERS.jsonl].
Written with Claude."""
import sys
sys.path.insert(0, "../e213"); import json, re; import schemes213 as V
from collections import Counter
part, q, paths = sys.argv[1], sys.argv[2], sys.argv[3:]; Q = json.load(open(q + ".cand.json")); good = {t: V.K((V.V85 if part == "known" else V.ref)[t]) for t in Q}; pool = V.TEST if part == "known" else V.VAL; yes, n, none, cut = Counter(), Counter(), 0, 0
for p in paths:
    for r in map(json.loads, open(p)):
        _, t, i = r["id"].split("|"); cut += sum(r["cut"])
        for x in r["texts"]:
            m = re.findall(r"verdict\W{0,8}\s*(right|wrong|correct|incorrect)", x, re.I); none += not m
            if m: n[t, int(i)] += 1; yes[t, int(i)] += m[-1].lower() in ("right", "correct")
share = lambda t, i: yes[t, i] / n[t, i] if n[t, i] else 0; W = [share(t, i) for t in Q for i, (k, _) in enumerate(Q[t]) if k == good[t]]; O = [share(t, i) for t in Q for i, (k, _) in enumerate(Q[t]) if k != good[t]]
print(f"{len(paths)} model(s), {sum(n.values())} verdicts, {none} without one, reasoning cut {cut} | wanted results accepted {sum(W) / max(len(W), 1):.0%} ({len(W)}), other results accepted {sum(O) / max(len(O), 1):.0%} ({len(O)})")
ok, base = [], []
for t in sorted(Q, key=lambda t: int(t[5:])):
    b = max(range(len(Q[t])), key=lambda i: (share(t, i), Q[t][i][1])); right = Q[t][b][0] == good[t]; ok += [t] * right; now = V.K(V.answer(pool[t])) == good[t]; base += [t] * now
    if part == "known": print(f"{t[5:]:>4} {'*' if right else ' '} " + " ".join(f"{'>' if k == good[t] else ''}{yes[t, i]}/{n[t, i]}({w})" for i, (k, w) in enumerate(Q[t])))
print(f"most accepted result is the wanted one: {len(ok)} of {len(Q)} (vote now {len(base)}); better {len(set(ok) - set(base))} {' '.join(t[5:] for t in ok if t not in base)}, worse {len(set(base) - set(ok))} {' '.join(t[5:] for t in base if t not in ok)}")
for need in (0.25, 0.5, 0.75, 1.0):  # only switch if the voted result is accepted less often by at least this margin
    r = 0
    for t in Q:
        k0 = V.K(V.answer(pool[t])); i0 = next((i for i, (k, _) in enumerate(Q[t]) if k == k0), None); b = max(range(len(Q[t])), key=lambda i: (share(t, i), Q[t][i][1])); r += (Q[t][b][0] if i0 is None or share(t, b) - share(t, i0) >= need else k0) == good[t]
    print(f"   switch only if accepted at least {need:.0%} more often: {r}")
