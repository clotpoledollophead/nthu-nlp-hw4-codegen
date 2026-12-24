"""E355: the second final submission as a real second chance. Kaggle counts the better one of two chosen files on the private part. Version 91 and 92 differ in one answer, so together they are hardly better than one of them. The second file takes, on the closest
decisions, the result with the second highest probability. Which decisions: the set that maximises the expected value of "better file of the two" on the private part.
Probabilities: conditional logit over the results of a disputed task (as in E309). Short descriptions: one weight per kind of evidence, kept close to the notebook's by the penalty, fitted on train/dev and on the practice set when it exists. Precise descriptions: only 6 labelled tasks have
another right result, too few for single weights, so the notebook's own sum of log-odds gets one common factor and one constant; for the test the share of tasks in which another result is right is estimated without labels (EM, Saerens et al. 2002, as in E346). A task can also have no right result among its candidates. No task numbers, no leaderboard scores, no reference
results of the test. Usage: hedge355.py TAG_TEST SUBMISSION.csv [OUT.csv]   Env SHORT2=TAG: use the practice set too; KINDS_S, KINDS_E: kinds of evidence. Written with Claude."""
import csv, json, math, os, sys
import numpy as np
ARGS = sys.argv[1:]; TAG_ = ARGS[0]; H5 = os.path.dirname(os.path.abspath(__file__)); O5 = f"{H5}/.."; SUB = os.path.abspath(ARGS[1]); OUT5 = os.path.abspath(ARGS[2]) if len(ARGS) > 2 else None
sys.argv = ["x", TAG_] + ([os.environ["SHORT2"]] if os.environ.get("SHORT2") else []); os.environ.setdefault("KEPT308", "kept308_form.json"); sys.path.insert(0, f"{O5}/e309")
from fit309 import *
csv.field_size_limit(10 ** 9); KS, KE = os.environ.get("KINDS_S", "J P T C").split(), os.environ.get("KINDS_E", "J P R T G").split(); SETS["style"] = C["style"]
rows = list(csv.DictReader(open(SUB))); NOW = {r["task_id"]: json.loads(r["outputs"]) for r in rows}
prior = lambda ks: np.array([0.0] + [0.0 if k[0] == "C" else 1.0 if k in ("P", "PS") else 0.54 for k in ks])  # the notebook's weights
def features(cs, own): return np.array([feats(c, KS) for c in cs]) if own else np.array([[1.0, total(c, KE)] for c in cs])
def labelled_tasks(m, own):
    G = {}; out = []
    for k, c in SETS[m].items(): G.setdefault(k.split("|")[0], []).append(c)
    for t, cs in G.items():
        r = V.K(L[m][t]["ref"]); right = [0] if V.K(json.loads(cs[0]["old"])) == r else [i + 1 for i, c in enumerate(cs) if V.K(json.loads(c["new"])) == r]; out.append((t, features(cs, own), right[0] if right else None))
    return out
def groups(own):
    G = {}
    for k, c in C["test"].items():
        if c["own"] == own: G.setdefault(k.split("|")[0], []).append(c)
    return G
def softmax(x, w, add):
    s = np.concatenate([[0.0], x @ w + add]); p = np.exp(s - s.max()); return p / p.sum()
def shift(train, new, w):
    rate = lambda X, a: float(np.mean([1 - softmax(x, w, a)[0] for x in X])); p0 = p1 = rate(train, 0.0)
    for _ in range(500):
        a = math.log(p1 / (1 - p1)) - math.log(p0 / (1 - p0)); q = min(.98, max(.005, rate(new, a)))
        if abs(q - p1) < 1e-7: break
        p1 = q
    return a, p0, p1
def table(own):
    """{task: (probability of the answer in the file, probability of the best other result, that result)} for the disputed test tasks."""
    ks = KS if own else ["sum"]; D = labelled_tasks("orig" if own else "style", own) + (labelled_tasks("short2", own) if own and "short2" in SETS else []); w = fit(D, 1.0, prior(ks) if own else np.array([0.0, 1.0])); none = sum(y is None for *_, y in D) / len(D)
    G = groups(own); X = {t: features(cs, own) for t, cs in G.items()}; add, p0, p1 = shift([x for _, x, y in D if y is not None], list(X.values()), w)
    print(f"{'short' if own else 'precise'}: weights", " ".join(f"{k}{v:+.2f}" for k, v in zip(["const"] + ks, w)), f"| other result right: labelled {p0:.2f} -> test {p1:.2f} | no right candidate {none:.2f} | {len(G)} disputed test tasks"); T = {}
    for t, cs in G.items():
        p = softmax(X[t], w, add) * (1 - none); res = [json.loads(cs[0]["old"])] + [json.loads(c["new"]) for c in cs]; now = next((i for i, r in enumerate(res) if V.K(r) == V.K(NOW[t])), None)
        if now is None: print("   the file's answer is not among the candidates:", t); continue
        best = max((i for i in range(len(res)) if i != now), key=lambda i: p[i]); T[t] = (float(p[now]), float(p[best]), res[best])
    return T
def value(chosen, T, part=2 / 3):
    """Expected gain of "better of the two files" over the first file alone, in tasks of the private part (a task is private with probability 2/3)."""
    d = {0: 1.0}
    for t in chosen:
        a, b, _ = T[t]; n = {}
        for k, q in d.items():
            for s, r in ((1, part * b), (-1, part * a), (0, 1 - part * (a + b))): n[k + s] = n.get(k + s, 0) + q * r
        d = n
    return sum(k * q for k, q in d.items() if k > 0)
if __name__ == "__main__":
    T = {**table(True), **table(False)}; chosen, best = [], 0.0
    while True:
        v, t = max((value(chosen + [t], T), t) for t in T if t not in chosen)
        if v <= best + 1e-4: break
        chosen.append(t); best = v
        print(f"{len(chosen):2} {t:10} answer {T[t][0]:.2f} runner-up {T[t][1]:.2f} -> expected gain {v:.3f} tasks")
        if len(chosen) >= 40: break
    print(f"{len(chosen)} answers differ; expected gain {best:.2f} private tasks ({best / 400:.4f}); expected right answers changed by the second file alone: {sum(T[t][1] - T[t][0] for t in chosen):+.2f}")
    if OUT5:
        with open(OUT5, "w", newline="") as f:
            z = csv.DictWriter(f, fieldnames=rows[0].keys()); z.writeheader(); z.writerows({**r, "outputs": json.dumps(T[r["task_id"]][2])} if r["task_id"] in chosen else r for r in rows)
        print("wrote", OUT5)
