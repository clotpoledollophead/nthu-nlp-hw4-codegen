"""E218b (user: "wasnt there a small qwen coder model finetuned on lora?"): the LoRA fine-tuned Qwen2.5-Coder-1.5B-Instruct of V31-V61 (saved answers to the original descriptions, v66 pools)
in the slot of Qwen3-8B, next to Coder-7B and Qwen3.5-9B. Saved answers only. Written with Claude."""
import json
from collections import Counter
import swap218 as S, schemes213 as V
T = json.load(open("../v66/pool_test.json")); L = json.load(open("../v66/pool_val.json"))
def small(P, t):
    r = []
    for name, o, *_ in P.get(t, []):
        if name != "s1": continue
        try: o = o or []; V.K(o); r.append(o)
        except OverflowError: r.append([])
    return r
print("samples per task: test", Counter(len(small(T, t)) for t in V.TEST).most_common(3), "| labelled", Counter(len(small(L, t)) for t in V.VAL).most_common(3))
gl = {t: V.K(V.ref[t]) for t in V.VAL}
def show(name, w7, w8, w35, total=0):
    f = lambda pool, P, t: S.vote([(pool[t]["c7"], w7), (pool[t]["q3"], w8), (pool[t]["q35"], w35)] + ([(small(P, t), total / max(len(small(P, t)), 1))] if total else []))
    a = {t: f(V.TEST, T, t) for t in V.TEST}; b = {t: f(V.VAL, L, t) for t in V.VAL}; d = [t[5:] for t in S.REST if a[t] != S.good[t]]
    print(f"{name:56s} known {sum(a[t] == S.good[t] for t in S.KN):2d}/24 | rest changed {len(d):3d} {' '.join(d) if len(d) < 24 else ''} | labelled {sum(b[t] == gl[t] for t in V.VAL)}/128")
show("7B + 8B + 9B (everywhere)", 1, 10, 10); show("7B + 9B", 1, 0, 10)
for total in (10, 20, 40): show(f"7B + 9B + LoRA 1.5B ({total} votes in total)", 1, 0, 10, total)
show("LoRA 1.5B alone", 0, 0, 0, 1); show("7B alone", 1, 0, 0); show("9B alone", 0, 0, 1); show("LoRA 1.5B (40) + 9B, no 7B", 0, 0, 10, 40)
fix = [t[5:] for t in S.KN if small(T, t) and (lambda c: c and c.most_common(1)[0][0] == S.good[t])(Counter(V.K(o) for o in small(T, t) if o and not V.none(o)))]; print("known tasks the LoRA model gets right by majority:", " ".join(fix)); print("known tasks with at least one right LoRA sample:", " ".join(t[5:] for t in S.KN if any(o and V.K(o) == S.good[t] for o in small(T, t))))
