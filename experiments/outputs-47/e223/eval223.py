"""E223: the second look (ES prompt) of Qwen3.5-9B on the 24 affected tasks with 16,384 instead of 6,144 reasoning tokens. V85's answers are the reference (not gold labels). Written with Claude."""
import sys; sys.path.insert(0, "../e216"); from common216 import *
import schemes213 as V
from collections import Counter
old = {k[3:]: v for k, v in json.load(open("../e216/outs216_q35.json")).items() if k.startswith("ES|")}; new, cut, n = {}, 0, 0
for r in map(json.loads, open("es16_q35.jsonl")):
    t = r["id"].split("|")[1]; cut += sum(r["cut"]); n += len(r["cut"]); new[t] = list(g["sandbox_pool"].map(lambda s: g["collect_outputs"](ROW[t], g["clean_code"](s, ROW[t])), r["texts"]))
json.dump(new, open("outs223.json", "w"))
def maj(L): c = Counter(V.K(o) for o in L if o and not V.none(o)); return c.most_common(1)[0][0] if c else None
good = {t: V.K(V.V85[t]) for t in KNOWN}; f = lambda D: ({t for t in KNOWN if maj(D.get(t, [])) == good[t]}, sum(V.K(o) == good[t] for t in KNOWN for o in D.get(t, []) if o))
(a, x), (b, y) = f(old), f(new); print(f"second look: majority like V85 {len(a)} -> {len(b)} of 24 (+{' '.join(t[5:] for t in b - a) or '-'} | -{' '.join(t[5:] for t in a - b) or '-'}), programs {x} -> {y} of 96, reasoning cut now {cut} of {n}")
