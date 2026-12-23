"""Labelled tasks, existing answers: when at least 7 of the 8 reasoning samples (Qwen3-8B without repair + Qwen3.5-9B) agree on something else than the 7B's majority, who is
right? Also with Ornith's 4 samples. The same question as the extra rule of E209 (new samples, original wording); this one uses the reworded validation prompts. Written with Claude."""
import json
from collections import Counter
import try73 as T
V = json.load(open("../v77/pool_val.json")); REF = json.load(open("../e209/ref.json")); O = json.load(open("../v82/orn_val.json"))
def KK(k):
    try: return T.K(json.loads(k))
    except OverflowError: return k
R = {t: KK(v if isinstance(v, str) else json.dumps(v)) for t, v in REF.items() if t in V}
def maj(ks):
    c = Counter(KK(k) for k in ks if k); return c.most_common(1)[0] if c else (None, 0)
S = lambda t, s: [x[0] for x in V[t].get(s, [])]
for name, think, n in (("Qwen3-8B + Qwen3.5-9B", lambda t: S(t, "q3raw") + S(t, "q35"), 8), ("Qwen3.5-9B + Ornith", lambda t: S(t, "q35") + O[t], 8), ("Qwen3-8B + Ornith", lambda t: S(t, "q3raw") + O[t], 8), ("all three", lambda t: S(t, "q3raw") + S(t, "q35") + O[t], 12)):
    for lo in ((n - 1, n - 3) if n == 8 else (n - 2, n - 5)):
        c = Counter(); L = []
        for t in R:
            a, m = maj(think(t)); b, k = maj(S(t, "c7"))
            if a and b and a != b and m >= lo: w = "reasoning" if a == R[t] else "7B" if b == R[t] else "neither"; c[w] += 1; v = KK(T.base76(V[t])[0]); L.append((t[5:], w, f"{m}/{n}", f"7B {k}/40", "vote " + ("= reasoning" if v == a else "= 7B" if v == b else "other")))
        print(f"{name}, at least {lo} of {n} agree against the 7B's majority: {dict(c)}"); [print("     ", *x) for x in L]
