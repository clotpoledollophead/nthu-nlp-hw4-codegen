"""Every test task whose V87 answer differs from an earlier version: description, calls, both answers. For reading only. Usage: read87.py VERSION [NEW.csv]. Written with Claude."""
import csv, json, sys
from pathlib import Path
import compare_base87_lib as L
O = Path(__file__).resolve().parent.parent; D = {r["task_id"]: r for r in map(json.loads, open(O.parent / "data/test.jsonl", encoding="utf-8-sig"))}
old, new = L.read(O / f"submission-v{sys.argv[1]}.csv"), L.read(sys.argv[2] if len(sys.argv) > 2 else O / "submission-v87.csv"); s = lambda x: json.dumps(x, ensure_ascii=False); cut = lambda x, n=150: x if len(x) <= n else x[:n - 3] + "..."
for t in sorted((t for t in old if not L.same(old[t], new[t])), key=lambda t: int(t[5:])):
    print(f"--- {t[5:]}: {D[t]['prompt'].split(chr(10) + chr(10) + 'Implement')[0].strip()} | {D[t]['prompt'].split('def ')[-1].split(':')[0].strip()[:70]}")
    k = 0
    for c, a, b in zip(D[t]["inputs"], old[t], new[t]):
        if not L.same(a, b) and k < 2: k += 1; print(f"   {cut(c, 130)}\n      V{sys.argv[1]}: {cut(s(a))}\n      V87: {cut(s(b))}")
    print(f"   ({sum(not L.same(a, b) for a, b in zip(old[t], new[t]))} of {len(new[t])} calls differ)")
