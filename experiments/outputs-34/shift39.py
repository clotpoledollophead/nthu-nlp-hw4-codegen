"""E92: covariate-shift reweighting of the offline tasks (Shimodaira, JSPI 2000).
A logistic-regression classifier (word 1-2-grams + length features, numpy) separates the 600 test descriptions from
the 131 offline descriptions (original or test-style rewrites). Each offline task gets the importance weight
w = p(test | x) / p(offline | x) (5-fold cross-fitted, normalised to mean 1, optionally tempered w**lambda).
The per-task gains of each version over V21 (sel38_*_pertask.json) are then reweighted and compared with public."""
# Generative AI usage: written with help from Claude (Anthropic).
import json, re, sys
from collections import Counter
import numpy as np
sys.path.insert(0, "/home/S115065538/nthu-nlp-hw4-codegen/outputs-30")
import sel30 as S
ROOT = S.ROOT
desc = lambda prompt: prompt.split("\n\nImplement this Python function:")[0].strip()
test = [desc(json.loads(l)["prompt"]) for l in open(ROOT / "data/test.jsonl")]
rw = json.loads((ROOT / "outputs-31/rewrites31.json").read_text())
PUBLIC = {"v25b (Seed x1.5)": 0.0, "v22 (Seed T0.7)": -3.3, "v26 (test-style shots)": -3.9, "v28 (7B TDP)": -3.9}


def tokens(s):
    w = re.findall(r"[a-z]+|\d+|[^\sa-z\d]", s.lower())
    return w + [a + "_" + b for a, b in zip(w, w[1:])]


def featurize(docs, vocab=None):
    if vocab is None:
        df = Counter(t for d in docs for t in set(tokens(d)))
        vocab = {t: i for i, t in enumerate(sorted(t for t, c in df.items() if c >= 3))}
    X = np.zeros((len(docs), len(vocab) + 3))
    for i, d in enumerate(docs):
        for t in tokens(d):
            if t in vocab:
                X[i, vocab[t]] = 1.0
        n = len(d.split())
        X[i, -3:] = [np.log1p(n), d.count(",") / max(n, 1), float(bool(re.search(r"\(e\.g\.|for example|if |return", d.lower())))]
    return X, vocab


def fit(X, y, l2=1.0, steps=800, lr=0.5):
    Xb = np.hstack([X, np.ones((len(X), 1))]); w = np.zeros(Xb.shape[1])
    cw = np.where(y == 1, len(y) / (2 * y.sum()), len(y) / (2 * (1 - y).sum()))  # balanced classes
    for _ in range(steps):
        p = 1 / (1 + np.exp(-Xb @ w))
        g = Xb.T @ (cw * (p - y)) / len(y) + l2 * np.r_[w[:-1], 0] / len(y)
        w -= lr * g
    return w


def predict(w, X):
    return 1 / (1 + np.exp(-np.hstack([X, np.ones((len(X), 1))]) @ w))


def auc(p, y):
    pos, neg = p[y == 1], p[y == 0]
    return (pos[:, None] > neg[None, :]).mean() + 0.5 * (pos[:, None] == neg[None, :]).mean()


out = []
for kind in ("orig", "rw"):
    per = json.load(open(ROOT / f"outputs-34/sel38_{kind}_pertask.json"))
    tasks = list(per["v21"])
    off = [rw[t] if kind == "rw" else desc(S.BY_ID[t]["prompt"]) for t in tasks]
    docs = test + off; y = np.r_[np.ones(len(test)), np.zeros(len(off))]
    rng = np.random.default_rng(2026); fold = rng.integers(0, 5, len(docs)); p = np.zeros(len(docs))
    for f in range(5):
        tr = fold != f
        Xtr, voc = featurize([d for d, k in zip(docs, tr) if k]); Xte, _ = featurize([d for d, k in zip(docs, tr) if not k], voc)
        p[~tr] = predict(fit(Xtr, y[tr]), Xte)
    po = np.clip(p[len(test):], 0.02, 0.98)
    out.append(f"== {kind} descriptions: classifier AUC test vs offline (5-fold) {auc(p, y):.3f}")
    for lam in (0.5, 1.0):
        w = (po / (1 - po)) ** lam; w = w / w.mean()
        ess = w.sum() ** 2 / (w ** 2).sum()
        out.append(f"  lambda {lam}: effective tasks {ess:.0f}/{len(tasks)}, max weight {w.max():.1f}")
        for k in per:
            if k == "v21":
                continue
            d = np.array([per[k][t] - per["v21"][t] for t in tasks])
            plain, rew = d.sum(), (w * d).sum()
            se = np.sqrt(len(d)) * np.std(w * d)
            pub = PUBLIC.get(k)
            out.append(f"    {k:26s} plain {plain:+6.2f}  reweighted {rew:+6.2f} (se {se:4.2f})"
                       + (f"   public {pub:+.1f}" if pub is not None else ""))
    top = np.argsort(-po)[:5]; bot = np.argsort(po)[:3]
    out.append("  most test-like offline tasks: " + "; ".join(f"{tasks[i]} {po[i]:.2f}" for i in top))
    out.append("  least test-like: " + "; ".join(f"{tasks[i]} {po[i]:.2f}" for i in bot))
print("\n".join(out)); open(ROOT / "outputs-34/shift39.log", "w").write("\n".join(out) + "\n")
