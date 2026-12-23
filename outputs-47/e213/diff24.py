import sys; sys.path.insert(0, "../e216")
from common216 import *
import schemes213 as V
for t in sorted(KNOWN, key=lambda t: int(t[5:])):
    b = json.loads(V.K(V.answer(V.TEST[t]))); n = 0
    for inp, x, y in zip(ROW[t]["inputs"], V.V85[t], b):
        if V.K(x) != V.K(y) and n < 2: print(f"{t[5:]:>4} {inp[:110]} | V85 {json.dumps(x)[:80]} | plain {json.dumps(y)[:80]}"); n += 1
