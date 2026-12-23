"""E225: TwIL-8B alone and in the place of each of the three models, on both labelled sets (real answers). Rule (written before the results): TwIL in the place of Qwen3-8B, or of another model, must
reach >= 222 of 256, with neither set below today's 104 and 115. Written with Claude."""
import sys; sys.path.insert(0, "../e221"); import eval221 as E
from eval221 import *
H = Path(__file__).resolve().parent; T = {}; cut = n = 0
for r in map(json.loads, open(H / "twil_orig_out.jsonl")):
    cut += sum(r["cut"]); n += len(r["cut"]); T[r["id"]] = list(g["sandbox_pool"].map(lambda s: g["collect_outputs"](ROW[r["id"]], g["clean_code"](s, ROW[r["id"]])), r["texts"]))
json.dump(T, open(H / "outs225.json", "w")); maj = lambda L: (lambda c: c.most_common(1)[0][0] if c else None)(Counter(V.K(o) for o in L if o and not V.none(o)))
print(f"original descriptions, alone: TwIL-8B {sum(maj(T[t]) == REFS[t] for t in T)} of {len(T)} (7B 100, Qwen3-8B 102, Qwen3.5-9B 99), right programs {sum(V.K(o) == REFS[t] for t in T for o in T[t] if o)} of {n}, reasoning cut {cut}")
style = {"none": 115, "Qwen3-8B": 116, "Qwen3.5-9B": 114, "7B": 114}  # with TwIL on the reworded descriptions, measured in E210
base = {t: V.K(V.answer(P[t])) for t in P}
def vote3(m): return V.K(V.answer(m))
for name, f in {"Qwen3-8B": lambda m, x: dict(m, q3=x, q3first=x), "Qwen3.5-9B": lambda m, x: dict(m, q35=x), "7B": lambda m, x: dict(m, c7=[o for o in x for _ in range(10)])}.items():
    a = {t: vote3(f(P[t], T[t])) for t in P}; k = sum(a[t] == REFS[t] for t in P); up = [t[5:] for t in P if a[t] == REFS[t] != base[t]]; dn = [t[5:] for t in P if base[t] == REFS[t] != a[t]]
    print(f"TwIL instead of {name}: original {k} (+{' '.join(up) or '-'} | -{' '.join(dn) or '-'}) + reworded {style[name]} = {k + style[name]} (now 219)", "PASSES" if k + style[name] >= 222 and k >= 104 and style[name] >= 115 else "")
