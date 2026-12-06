"""E72: sampling temperature for the small (<= 2B) models, frozen, on the 131 labelled tasks.
Models: Qwen2.5-Coder-1.5B-Instruct, VerlTool AceCoder-GRPO-1.5B, Yi-Coder-1.5B-Chat. For each temperature there are
two sets of 1 greedy + 8 samples (sampling seeds 0 and 1; at T=1.0 the default-seed set and seed 1), so 16 samples.
Reported: pass@1 (mean over the 16 samples), coverage (any of greedy + 16 correct), and the expected vote of
greedy + 8 samples, averaged over 300 random draws of 8 from the 16 (ties go to the greedy answer).
"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, random, statistics
from collections import Counter
import sel30 as S

MODELS = {"Qwen2.5-Coder-1.5B": "qwen2.5-coder-1.5b", "VerlTool-GRPO-1.5B": "verltool-acecoder-grpo-1.5b",
          "Yi-Coder-1.5B": "yi-coder-1.5b"}
TEMPS = ["0.2", "0.4", "0.6", "0.8", "1.0", "1.2"]
cache = json.loads(S.CACHE_P.read_text()) if S.CACHE_P.exists() else {}


def sets(tag, t):
    names = [tag, f"{tag}-T1.0-s1"] if t == "1.0" else [f"{tag}-T{t}-s0", f"{tag}-T{t}-s1"]
    return [S.load(n) for n in names]


def evaluate(tag, t):
    A, B = sets(tag, t)
    rng = random.Random(2026); p1 = cov = greedy = 0.0; votes = [0] * 300
    for task in A:
        if task not in S.BY_ID or task not in B:
            continue
        r = S.BY_ID[task]; inputs = S.g["assert_inputs"](r) or []
        texts = A[task]["greedy"] + A[task]["samples"] + B[task]["samples"]
        codes = [S.g["clean_code"](a, r) for a in texts]
        todo = [c for c in dict.fromkeys(codes) if f"{task}\n{c}" not in cache]
        if todo:
            if inputs:
                _, outs = S.g["run_candidates"](dict(r, inputs=inputs), todo)
                outs = [json.dumps(S.g["canonical"](o), sort_keys=True) if o else None for o in outs]
            else:
                outs = [None] * len(todo)
            for c, o in zip(todo, outs):
                cache[f"{task}\n{c}"] = [o, S.g["passes_dev"](r, c)]
        res = [cache[f"{task}\n{c}"] for c in codes]
        g0, smp = res[0], res[1:]
        greedy += g0[1]; p1 += sum(x[1] for x in smp) / len(smp); cov += any(x[1] for x in res)
        for d in range(300):
            cand = [g0] + rng.sample(smp, 8)
            if not inputs:
                votes[d] += g0[1]; continue
            cnt, first = Counter(o for o, _ in cand if o is not None), {}
            for j, (o, _) in enumerate(cand):
                if o is not None:
                    first.setdefault(o, j)
            if not cnt:
                votes[d] += g0[1]; continue
            w = max(cnt, key=lambda o: (cnt[o], -first[o]))
            votes[d] += cand[first[w]][1]
    return greedy, p1, cov, statistics.mean(votes), statistics.pstdev(votes)


L = ["E72 small-model temperature (frozen models, 131 tasks; vote = greedy + 8 of 16 samples, mean of 300 draws)",
     f"{'model':20s} {'T':>4s} {'greedy':>6s} {'pass@1':>7s} {'cover(17)':>9s} {'vote':>6s} {'sd':>4s}"]
for name, tag in MODELS.items():
    for t in TEMPS:
        try:
            gr, p1, cov, v, sd = evaluate(tag, t)
        except FileNotFoundError as e:
            L.append(f"{name:20s} {t:>4s} missing {e.filename}"); continue
        L.append(f"{name:20s} {t:>4s} {gr:6.0f} {100 * p1 / 131:6.1f}% {cov:9.0f} {v:6.1f} {sd:4.1f}")
S.CACHE_P.write_text(json.dumps(cache))
print("\n".join(L)); (S.OUT / "small30.log").write_text("\n".join(L) + "\n")
