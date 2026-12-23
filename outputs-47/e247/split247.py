"""E247: which test descriptions are in the collection's own wording and which were rewritten? Only the train/dev descriptions are known to be "own"; the test is a mixture. Partially supervised naive Bayes with EM
(Liu et al. 2002, S-EM): start with own = train/dev, other = test, then repeat: weights of the test descriptions = their current probability. Every train/dev description is scored by a model that has not seen it
(10 folds). A test description counts as "own" if its score is above the lowest 10% of the held-out train/dev scores. Optionally the 7B's log-probabilities (word247.py) as a second classifier.
The style wordings of the labelled tasks (rewritten by Qwen3-8B) are only used to check it. Usage: split247.py [word_7b.json]. Writes split247.json. Written with Claude."""
import json, math, random, re, sys
from collections import Counter
from pathlib import Path
H = Path(__file__).resolve().parent; J = lambda p: [json.loads(l) for l in open(H.parents[1] / "data" / p)]
clean = lambda x: re.sub(r"\s*https?://\S+|\s*geeksforgeeks\S+", "", " ".join(x.split("\n\nImplement")[0].split()))
OWN = {r["task_id"]: clean(r["prompt"]) for f in ("train.jsonl", "dev.jsonl") for r in J(f)}; TEST = {r["task_id"]: clean(r["prompt"]) for r in J("test.jsonl")}
def feats(x): w = re.findall(r"[a-z]+|[^\sa-z]", x.lower()); w = ["<s>"] + w; return sorted(set(w[1:]) | {" ".join(p) for p in zip(w, w[1:])})
def fit(own, other):
    """own: feature lists; other: (feature list, weight of being rewritten). Bernoulli naive Bayes on features seen at least 3 times, only features that are present count."""
    a, b, c = Counter(), Counter(), Counter(); [a.update(f) for f in own]; [c.update(f) for f, _ in other]
    for f, w in other:
        for x in f: b[x] += w; a[x] += 1 - w
    na, nb = len(own) + sum(1 - w for _, w in other), sum(w for _, w in other); c.update(Counter(x for f in own for x in f)); return {x: math.log((a[x] + .5) / (na + 1)) - math.log((b[x] + .5) / (nb + 1)) for x in c if c[x] >= 3}, na, nb
score = lambda m, f: sum(m.get(x, 0) for x in f) / max(len(f), 1) ** 0.5
def em(own, test, rounds=8):
    W = [1.0] * len(test)
    for _ in range(rounds):
        m, na, nb = fit(own, list(zip(test, W))); z = [score(m, f) for f in test]; W = [1 / (1 + math.exp(max(-30, min(30, x)))) for x in z]
    return m
if __name__ == "__main__":
    own, te = {t: feats(d) for t, d in OWN.items()}, {t: feats(d) for t, d in TEST.items()}; ids = sorted(own); random.Random(2026).shuffle(ids); held = {}
    for f in range(10): m = em([own[t] for i, t in enumerate(ids) if i % 10 != f], list(te.values())); held.update({t: score(m, own[t]) for i, t in enumerate(ids) if i % 10 == f})
    m = em(list(own.values()), list(te.values())); S = {t: score(m, f) for t, f in te.items()}; cut = sorted(held.values())[len(held) // 10]; R = {t: v for t, v in S.items() if v >= cut}
    auc = lambda a, b: sum((x > y) + .5 * (x == y) for x in a for y in b) / len(a) / len(b); style = {}
    try: V63 = json.load(open(H.parent / "val63/rewrites.json")); style = {t: score(m, feats(clean(d if isinstance(d, str) else str(d)))) for t, d in V63.items()}
    except Exception as e: print("style wordings not read:", e)
    print(f"naive Bayes with EM: AUC train/dev (held out) against test {auc(held.values(), S.values()):.3f} | cut {cut:.2f} | test descriptions in the own wording: {len(R)} of {len(S)}"); print("style wordings above the cut:", sum(v >= cut for v in style.values()), "of", len(style), "| AUC own against style", round(auc(held.values(), style.values()), 3) if style else "")
    print("typical for own:", sorted(m, key=lambda x: -m[x])[:14], "| typical for rewritten:", sorted(m, key=lambda x: m[x])[:22]); json.dump({"cut": cut, "test": S, "own": held}, open(H / "split247.json", "w"))
    q = sorted(S, key=S.get); [print(f"   {S[t] - cut:+.2f} {t[5:]}: {TEST[t][:150]}") for t in q[::40]]
    g = lambda L: " ".join(f"{t}({S['MBPP/' + str(t)] - cut:+.1f})" for t in L); print("affected:", g((26, 104, 106, 387, 411, 534, 651, 857, 951)), "||", g((128, 143, 218, 241, 243, 374, 391, 452, 490, 652, 709, 838, 899, 906, 907))); print("V88 changes that were worse:", g((5, 160, 185, 211, 219, 236, 311, 776, 867)), "| 22:", g((22,)))
