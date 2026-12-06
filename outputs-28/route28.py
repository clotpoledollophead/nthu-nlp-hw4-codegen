"""E54: routing instead of voting for V21's two models (Seed-Coder-8B, Coder-7B), on the 131 benchmark tasks.

Uses ev26.json (V21's 18 executed candidates per task: Seed greedy, 7B greedy, 8 Seed samples, 8 7B samples).
Each model's own answer = the vote over its own 9 candidates. Routers choose one model per task:
  oracle       - a model whose own answer is correct, if any (upper bound for any router)
  confidence   - the model whose top output group holds the larger share of its own valid candidates
  margin       - same, but the top group's lead over the second group
  learned      - logistic regression on the task text (TF-IDF) + confidence features, leave-one-out
  hybrid       - joint vote when the two models' own answers agree, else the confidence router
Reference: joint vote (V21) and each model alone.
"""
# Generative AI usage: written with help from Claude (Anthropic).
import json
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
ev = json.loads((ROOT / "outputs-26/ev26.json").read_text())
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text())
import os
os.environ["HW4_DATA_DIR"] = str(ROOT / "data"); os.environ["HW4_OUTPUT_DIR"] = str(ROOT / "outputs-28")
g = {}
src = lambda i: "".join(nb["cells"][i]["source"])
exec(src(3), g)
text = {r["task_id"]: r["prompt"] for r in g["dev_rows"] + g["train_rows"]}

def idx(e):
    """Seed: greedy + 8 samples. Coder-7B: greedy + its samples (8 on dev/holdout, only 2 on the 80 V7 fit tasks)."""
    return {"seed": [0] + list(range(2, 10)), "c7": [1] + list(range(10, len(e["out"])))}


def own_vote(e, idx):
    """Winning candidate index among idx (ties to the earliest), its share and its lead over the runner-up."""
    outs = [(j, e["out"][j]) for j in idx]
    cnt = Counter(o for _, o in outs if o is not None)
    if not e["inputs"] or not cnt:
        return idx[0], 0.0, 0.0
    first = {}
    for j, o in outs:
        if o is not None:
            first.setdefault(o, j)
    ranked = sorted(cnt, key=lambda o: (-cnt[o], first[o]))
    lead = cnt[ranked[0]] - (cnt[ranked[1]] if len(ranked) > 1 else 0)
    valid = sum(cnt.values())
    return first[ranked[0]], cnt[ranked[0]] / valid, lead / valid


def joint(e):
    return own_vote(e, list(range(len(e["out"]))))[0]


tids = list(ev)
rows = []
for t in tids:
    e = ev[t]
    s = own_vote(e, idx(e)["seed"]); c = own_vote(e, idx(e)["c7"])
    agree = e["out"][s[0]] == e["out"][c[0]]
    rows.append(dict(t=t, split=e["split"], ok_s=e["ok"][s[0]], ok_c=e["ok"][c[0]], ok_j=e["ok"][joint(e)],
                     sh_s=s[1], sh_c=c[1], mg_s=s[2], mg_c=c[2], agree=agree))

n = len(rows)
res = {}
res["Seed alone (own vote)"] = sum(r["ok_s"] for r in rows)
res["Coder-7B alone (own vote)"] = sum(r["ok_c"] for r in rows)
res["V21 joint vote"] = sum(r["ok_j"] for r in rows)
res["oracle router (upper bound)"] = sum(r["ok_s"] or r["ok_c"] for r in rows)
res["confidence router (share)"] = sum(r["ok_s"] if r["sh_s"] >= r["sh_c"] else r["ok_c"] for r in rows)
res["confidence router (margin)"] = sum(r["ok_s"] if r["mg_s"] >= r["mg_c"] else r["ok_c"] for r in rows)
res["hybrid: vote if agree, else share"] = sum(
    r["ok_j"] if r["agree"] else (r["ok_s"] if r["sh_s"] >= r["sh_c"] else r["ok_c"]) for r in rows)

# Learned router, leave-one-out: label = which model to trust on tasks where exactly one of them is right.
import re
# TF-IDF (word unigrams + bigrams appearing in >= 2 tasks, sublinear tf, L2-normalised), written with numpy.
def toks(s):
    w = re.findall(r"[a-z_]+", s.lower())
    return w + [a + " " + b for a, b in zip(w, w[1:])]
docs = [toks(text[r["t"]]) for r in rows]
df = Counter(t for d in docs for t in set(d))
vocab = {t: i for i, t in enumerate(sorted(t for t, c in df.items() if c >= 2))}
X_txt = np.zeros((n, len(vocab)))
for i, d in enumerate(docs):
    for t, c in Counter(d).items():
        if t in vocab:
            X_txt[i, vocab[t]] = (1 + np.log(c)) * np.log((1 + n) / (1 + df[t]) + 1)
X_txt /= np.linalg.norm(X_txt, axis=1, keepdims=True) + 1e-12
X_num = np.array([[r["sh_s"], r["sh_c"], r["mg_s"], r["mg_c"], r["sh_s"] - r["sh_c"]] for r in rows])


def logreg(X, y, l2=1.0, steps=500, lr=0.5):
    """L2-regularised logistic regression by gradient descent; returns (w, b)."""
    w = np.zeros(X.shape[1]); b = 0.0
    for _ in range(steps):
        p = 1 / (1 + np.exp(-(X @ w + b)))
        w -= lr * (X.T @ (p - y) / len(y) + l2 * w / len(y)); b -= lr * (p - y).mean()
    return w, b


for name, X in (("learned router (text)", X_txt), ("learned router (text + confidence)", np.hstack([X_txt, X_num])),
                ("learned router (confidence only)", X_num)):
    correct = 0
    for i, r in enumerate(rows):
        train = [j for j, q in enumerate(rows) if j != i and q["ok_s"] != q["ok_c"]]
        y = np.array([float(rows[j]["ok_s"]) for j in train])  # 1 = Seed was the right one
        if len(set(y)) < 2:
            pick_seed = True
        else:
            w, b = logreg(X[train], y)
            pick_seed = X[i] @ w + b >= 0
        correct += r["ok_s"] if pick_seed else r["ok_c"]
    res[name] = correct

disagree = [r for r in rows if r["ok_s"] != r["ok_c"]]
print(f"131 tasks; the two models' own answers differ in correctness on {len(disagree)} tasks "
      f"(Seed right on {sum(r['ok_s'] for r in disagree)}, Coder-7B right on {sum(r['ok_c'] for r in disagree)})")
for k, v in res.items():
    print(f"{k:38s} {v:3d}/{n}")
