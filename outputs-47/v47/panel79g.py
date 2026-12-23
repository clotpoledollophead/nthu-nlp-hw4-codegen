"""Idea S, part 7: full answer distribution per model for given test tasks. panel79g.py ID ... Written with Claude."""
import json, sys
from collections import Counter
import try73 as T, style79 as S
exec("_c = T.canon" + open("panel79f.py").read().split("_c = T.canon")[1].split("V = json")[0])
P = json.load(open("../v78/panel_test.json")); Q = json.load(open("../v77/pool_test.json")); K = lambda x: T.K(json.loads(x))
for n in sys.argv[1:]:
    t = f"MBPP/{n}"; r = S.test[t]; print(f"\n== {t} {S.D(r)}\n   inputs {json.dumps(r.get('test_input', r.get('inputs')))[:420]}  V77 {str(T.base76(Q[t])[0])[:150]}")
    src = {**P[t], "V77:7B": [k for k, b, c in Q[t]["c7"]], "V77:Qwen3-8B": [k for k, b, c in Q[t]["q3"]], "V77:Qwen3.5-9B": [k for k, b, c in Q[t]["q35"]]}
    al = Counter(K(k) for v in src.values() for k in v if k); names = {k: i + 1 for i, (k, _) in enumerate(al.most_common(6))}
    for k, i in names.items(): print(f"   {i}: {k[:170]}")
    for m, v in src.items(): c = Counter(names.get(K(k), "other") if k else "error" for k in v); print(f"     {m:15}", dict(c.most_common()))
