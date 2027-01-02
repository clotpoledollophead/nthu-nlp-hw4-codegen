"""E342, step 3: the small linear classifier on the internal states of the judge (Qwen3.5-9B) right before its answer letter. Feature of a comparison = state(first result shown as A) - state(first result shown as B), so exchanging the two results changes the sign. Trained
on "right result against wrong result" (kernel ridge regression to the target 1, every task of a set has the same total weight), judged on tasks that took no part in the training (10 folds by task, regularisation chosen inside the training folds). For comparison: the judge's
own letters at the same place. Usage: fit342.py STEM[,STEM...] [sets=orig,style,tshort,test] [depths=0,1,2,3] [out=TAG [field=NAME]]. Written with Claude."""
import json, math, os, sys
import numpy as np
A342 = sys.argv[1:]; A342[:1] = [",".join(os.path.abspath(x) for x in a.split(",")) for a in A342[:1]]; OPT2 = dict(a.split("=", 1) for a in A342[1:] if "=" in a); sys.argv = ["x", "none"]
from fit340 import META, K34, C, L, V, OK, READ, BE, LAMS, H34, O34, BASE34, auc, solve
import torch
sets = OPT2.get("sets", "orig,style,tshort,test").split(","); depths = [int(d) for d in OPT2.get("depths", "0,1,2,3").split(",")]; H_, PR = {}, {}
for stem in A342[0].split(","):
    J = json.load(open(f"{stem}.json")); X = np.load(f"{stem}.npy", mmap_mode="r"); p_ = {i: n for n, i in enumerate(J["ids"])}
    for i, n in p_.items(): H_[i] = np.asarray(X[n], np.float32)[depths]; PR[i] = J["p"][n]
PAIR = {}  # (set, task, key of the first result, key of the second one) -> feature, letters
for m in ("orig", "style", "test", "short2"):
    f = H34 / f"want342_{m}.json"
    if not f.exists(): continue
    for t, w in json.load(open(f)).items():
        for name, a, b in w["pairs"]:
            for s in (m, "tshort") if m == "test" and w["kind"] == "train" else (m,):
                i, j = f"{s}|{name}|old first", f"{s}|{name}|new first"
                if i in H_ and j in H_: PAIR[s, t, K34(a), K34(b)] = (H_[i] - H_[j], ((PR[i][0] - PR[i][1]) + (PR[j][1] - PR[j][0])) / 2, w["kind"])
keys = list(PAIR); F = np.stack([PAIR[k][0] for k in keys]); LET = np.array([PAIR[k][1] for k in keys]); train = np.array([PAIR[k][2] == "train" and k[0] in sets for k in keys]); task = np.array([k[1] for k in keys]); count = {}
for k, tr in zip(keys, train):
    if tr: count[k[:2]] = count.get(k[:2], 0) + 1
w = np.array([1 / count[k[:2]] if tr else 0 for k, tr in zip(keys, train)]); w = w / w[train].mean(); K = np.zeros((len(keys), len(keys)), np.float32)
for d in range(F.shape[1]):
    s = np.sqrt((F[train, d] ** 2).mean(0)) + 1e-6; D = torch.from_numpy(F[:, d] / s / math.sqrt(F.shape[2] * F.shape[1])); K += (D @ D.T).numpy()
K = torch.from_numpy(K).double(); W_ = torch.from_numpy(w).double(); T = sorted(set(task)); fold = {t: i % 10 for i, t in enumerate(np.random.RandomState(340).permutation(T))}; f = np.array([fold[t] for t in task]); out = np.zeros(len(keys)); picks = []
for k in range(10):
    tr = np.where(train & (f != k))[0]; te = np.where(f == k)[0]; best = None
    for lam in LAMS:
        score = np.zeros(len(tr))
        for q in range(4):
            a, b = tr[f[tr] % 4 != q], np.where(f[tr] % 4 == q)[0]
            if len(b): score[b] = (K[tr[b]][:, a] @ solve(K[a][:, a], W_[a], lam)).numpy()
        right = float((w[tr] * (score > 0)).sum() / w[tr].sum())
        if best is None or right > best[0]: best = (right, lam, score)
    picks.append(best[1]); z = np.concatenate([best[2], -best[2]]); y = np.concatenate([np.ones(len(tr)), np.zeros(len(tr))]); ww = np.concatenate([w[tr], w[tr]]); c = 1.0
    for _ in range(50): p = 1 / (1 + np.exp(-np.clip(c * z, -30, 30))); g, h = (ww * (p - y) * z).sum() + 1e-3 * c, (ww * p * (1 - p) * z * z).sum() + 1e-3; c -= g / h
    out[te] = (K[te][:, tr] @ solve(K[tr][:, tr], W_[tr], best[1])).numpy() * c
share = lambda v, r: (w[r] * (v[r] > 0)).sum() / w[r].sum()
print(f"{A342[0]} | sets {sets} | {int(train.sum())} pairs of {len(set(task[train]))} tasks; regularisation {picks}\n  right result preferred: " + ", ".join(f"{s}: trained {share(out, r):.3f}, own letters {share(LET, r):.3f}" for s in sets if (r := train & np.array([k[0] == s for k in keys])).any()))
VAL = {k: (o, l) for k, o, l in zip(keys, out, LET)}
def signals(m, t, new, old):
    """Signal for the new result (log-odds of the classifier, own letters), None if the comparison was not read."""
    x, o = K34(new), K34(old)
    if (m, t, o, x) in VAL: a, b = VAL[m, t, o, x]; return -a, -b
    if (m, t, x, o) in VAL: return VAL[m, t, x, o]
R = {}
for m in ("orig", "style", "test"):
    G = {}
    for key, c in C[m].items():
        t = key.split("|")[0]; v = signals(m, t, c["new"], c["old"])
        if v is None: continue
        R.setdefault(m, {})[key] = v
        if m == "test":
            if t not in READ or c["own"]: continue
            a, b = c["new"] in OK[t], c["old"] in OK[t]
        else: r = V.K(L[m][t]["ref"]); a, b = K34(c["new"]) == r, K34(c["old"]) == r
        if a != b:
            for n in (m, m + " clean") if m == "orig" else (m,):
                if not (n.endswith("clean") and t in BE): G.setdefault(n, ([], []))[0 if a else 1].append(v)
    for n, (a, b) in G.items(): print(f"  comparisons {n}: trained {auc([x[0] for x in a], [x[0] for x in b]):.3f}, own letters {auc([x[1] for x in a], [x[1] for x in b]):.3f} ({len(a)}/{len(b)}); right new ones preferred {sum(x[0] > 0 for x in a)}/{len(a)} (letters {sum(x[1] > 0 for x in a)}), right old ones {sum(x[0] < 0 for x in b)}/{len(b)} (letters {sum(x[1] < 0 for x in b)})")
if "out" in OPT2:
    for m, D in R.items():
        comp = json.load(open(O34 / f"v89nb/cache/comp_{m}{os.environ.get('BASE', BASE34)}.json"))
        for k, (a, b) in D.items(): comp[k][OPT2.get("field", "jstate")] = round(2 / (1 + math.exp(-max(-30, min(30, a)))) - 1, 4); comp[k]["letters"] = round(b, 4)
        (O34 / f"v89nb/cache/comp_{m}{OPT2['out']}.json").write_text(json.dumps(comp)); (O34 / f"v89nb/cache/duels_{m}{OPT2['out']}.json").write_text("{}")
    print("written:", OPT2["out"], {m: len(D) for m, D in R.items()})
