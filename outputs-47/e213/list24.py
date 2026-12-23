import sys; sys.path.insert(0, "../e216")
from common216 import *
import schemes213 as V
from collections import Counter
C = {m: json.load(open(f"../e216/outs216_{m}.json")) for m in ("q35", "q3")}
def tally(m, extra):
    c, first = Counter(), {}
    for o, w in [(o, 1) for o in m["c7"]] + [(o, 10) for o in m["q3"]] + [(o, 10) for o in extra]:
        if o and not V.none(o): k = V.K(o); c[k] += w; first.setdefault(k, len(first))
    return max(c, key=lambda k: (c[k], -first[k]))
d = lambda p: " ".join(p.split("\n\nImplement")[0].split())
for t in sorted(KNOWN, key=lambda t: int(t[5:])):
    m = V.TEST[t]; good = V.K(V.V85[t]); base = V.K(V.answer(m)); second = tally(m, C["q35"].get(f"ES|{t}", []) + C["q3"].get(f"ES|{t}", []))
    sig = re.search(r"def .*", RAW[t]["prompt"]).group(0); row = ROW[t]
    print(f"\n{t[5:]} | {d(RAW[t]['prompt'])}\n   {sig}\n   V85 reworded: {d(g['clarify'](RAW[t]['prompt']))}\n   call {row['inputs'][0][:90]} | V85 {json.dumps(V.V85[t][0])[:90]} | plain vote {json.dumps(json.loads(base)[0])[:90]} | plain {'same' if base == good else 'DIFFERENT'}, second look {'same' if second == good else 'different'}")
