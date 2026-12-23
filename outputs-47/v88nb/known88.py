"""For reading: the 24 affected test tasks, with V87's answer, the answer of the hand-reworded version V85 (only a proxy, not a gold label) and the support for both in each kind of evidence. Usage: known88.py [all|open]. Written with Claude."""
import sys; W = sys.argv[1:]; sys.argv = [sys.argv[0], "../submission-v88.csv"]
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open("read88.py").read())
for t in sorted(E.KNOWN, key=lambda t: int(t[5:])):
    r = TR[t]; a, b = old[t], V.V85[t]; d = [i for i, (x, y) in enumerate(zip(a, b)) if not L.same(x, y)]
    print(f"--- {t[5:]}: {' '.join(r['prompt'].split(chr(10) + chr(10) + 'Implement')[0].split())} | {r['prompt'].split('def ')[-1].split(':')[0].strip()[:80]}{'' if d else '   (V87 = V85)'}")
    for i in d[:2]: print(f"   {cut(str(r['inputs'][i]), 150)}\n      V87 {cut(js(a[i]), 150)}\n      V85 {cut(js(b[i]), 150)}")
    print(f"   V87: {sup(t, a)}"); print(f"   V85: {sup(t, b)}") if d else None
