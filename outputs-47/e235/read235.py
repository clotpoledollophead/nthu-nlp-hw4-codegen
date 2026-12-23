"""For reading: every test task whose answer differs between two CSV files: description, signature, calls, both answers, and how much support each answer has in every column (share of the programs).
Usage: read235.py NEW.csv [OLD.csv]. Written with Claude."""
import sys; A = sys.argv[1:]; sys.argv = sys.argv[:1]
from apply235 import *
old, new = L.read(A[1] if len(A) > 1 else "../submission-v87.csv"), L.read(A[0]); D = {}
for c in ("c7", "raw7b", "seed", "rawseed", "q3", "q3first", "q35"):
    try: D[c] = results(c)
    except FileNotFoundError: pass
cut = lambda x, n=170: x if len(x) <= n else x[:n - 3] + "..."; js = lambda x: json.dumps(x, ensure_ascii=False); n = 0
for t in sorted((t for t in old if not L.same(old[t], new[t])), key=lambda t: int(t[5:])):
    r = TROWS[t]; n += 1; sup = lambda a: " ".join(f"{c} {sum(V.K(o) == V.K(a) for o in D[c].get(t, []) if o) / max(len(D[c].get(t, [])), 1):.2f}" for c in D); d = [i for i, (a, b) in enumerate(zip(old[t], new[t])) if not L.same(a, b)]
    print(f"--- {t[5:]}{' *' if t in E.KNOWN else ''}: {' '.join(r['prompt'].split(chr(10) + chr(10) + 'Implement')[0].split())} | {r['prompt'].split('def ')[-1].split(':')[0].strip()[:80]}"); inp = r["inputs"] if isinstance(r["inputs"], list) else json.loads(r["inputs"]) if r["inputs"].startswith('["') else __import__("ast").literal_eval(r["inputs"])
    for i in d[:2]: print(f"   {cut(str(inp[i]), 150)}\n      old: {cut(js(old[t][i]))}\n      new: {cut(js(new[t][i]))}")
    print(f"   old {sup(old[t])}\n   new {sup(new[t])}")
print(n, "tasks differ")
