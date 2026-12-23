"""E214: which option the models choose. known: how often it is V85's answer (not a gold label); val: right choices against the labels, next to the vote's answer.
Usage: eval214.py known|val|test QUESTIONS.jsonl ANSWERS.jsonl [ANSWERS2.jsonl]. Written with Claude."""
import json, re, sys
from collections import Counter
sys.path.insert(0, "../e213"); import schemes213 as V
kind, q = sys.argv[1], json.load(open(sys.argv[2] + ".options.json")); C = {t: [] for t in q}
for p in sys.argv[3:]:
    for l in open(p):
        r = json.loads(l); _, t, k = r["id"].split("|"); m = re.findall(r"answer\W{0,6}\s*(?:option\s*)?\W{0,3}([A-F])\b", r["texts"][0], re.I); o = q[t]["orders"][int(k)]
        i = "ABCDEF".index(m[-1].upper()) if m else None; C[t].append(o[i] if i is not None and i < len(o) else None)
pool, ref = (V.VAL, V.ref) if kind == "val" else (V.TEST, V.V85); S = Counter()
for t in q:
    if not C[t]: continue
    opts = [V.K(o) for o in q[t]["options"]]; truth = opts.index(V.K(ref[t])) if V.K(ref[t]) in opts else None; vote = V.K(V.answer(pool[t])); c = Counter(x for x in C[t] if x is not None); top = c.most_common(1)[0] if c else (None, 0)
    ok, old = truth is not None and top[0] == truth, vote == V.K(ref[t]); S["tasks"] += 1; S["possible"] += truth is not None; S["vote right"] += old; S["choice right"] += ok; S["choice better"] += ok and not old; S["choice worse"] += old and not ok
    for need in range(len(C[t]) // 2 + 1, len(C[t]) + 1): S[f"vote unless {need}/{len(C[t])} agree"] += ok if top[1] >= need else old
    if kind == "known" or ok != old: print(f"{t[5:]:>4} right option chosen {c[truth] if truth is not None else '-'}/{len(C[t])} | most chosen {top[1]}x {opts[top[0]][:90] if top[0] is not None else ''} | vote {'right' if old else 'wrong'} | {'right answer not among the options' if truth is None else ''}")
print(dict(S))
