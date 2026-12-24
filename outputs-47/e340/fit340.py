"""E340, step 4: a small linear classifier on the internal states that Coder-7B has after reading "task + program". It is trained on differences "right result - wrong result" of the same task (kernel ridge regression to the target 1, every task has the same total
weight; the language model stays frozen), always judged on tasks that took no part in the training (10 folds by task; all versions of a task are in the same fold; the strength of the regularisation is chosen inside the training folds).
Labels: train/dev tasks: reference results; exact test descriptions: version 92's own answer. Usage: fit340.py STEM[,STEM...] [sets=orig,style,tshort,test] [blocks=all|DEPTH.PLACE,...] [out=TAG] [quiet] | rm=FILE | selftest. out=TAG: writes the calibrated signal
(-1 to 1, field "states") into copies of the comparisons, cache/comp_MODE{TAG}.json. Written with Claude."""
import json, math, os, sys
import numpy as np
from pathlib import Path
ARG340 = sys.argv[1:]; ARG340[:1] = [a if a == "selftest" else ("rm=" if a.startswith("rm=") else "") + ",".join(os.path.abspath(x) for x in a.removeprefix("rm=").split(",")) for a in ARG340[:1]]; OPT = dict(a.split("=", 1) for a in ARG340[1:] if "=" in a); H34 = Path(__file__).resolve().parent; O34 = H34.parent; BASE34 = os.environ.get("BASE", "_n92"); os.environ["TAG"] = BASE34; sys.argv = ["x"]; sys.path.insert(0, str(O34 / "v89nb"))
from score89 import V, C, L, OK, READ, BE, signal
import torch
torch.set_num_threads(int(os.environ.get("THREADS", 8))); META = json.load(open(H34 / "meta340.json")); K34 = lambda s: V.K(json.loads(s)); LAMS = (0.3, 1, 3, 10, 30, 100, 300); RNG = np.random.RandomState(340)
truth = lambda g: META[g]["ref"] if g.split("|")[0] in ("orig", "style") else META[g]["final"]
def auc(a, b): a, b = np.array(a), np.array(b); return float(((a[:, None] > b[None]) + (a[:, None] == b[None]) / 2).mean()) if len(a) and len(b) else float("nan")
def results(stems, blocks):
    """{(group, result): row} and the blocks of the mean state of every result."""
    index, B = {}, []
    for stem in stems:
        ids = json.load(open(f"{stem}.json"))["ids"]; X = np.load(f"{stem}.npy", mmap_mode="r"); name = [i.rsplit("|", 1)[0] for i in ids]
        for n in name: index.setdefault((n.rsplit("|", 1)[0], int(n.rsplit("|", 1)[1])), len(index))
        row = np.array([index[(n.rsplit("|", 1)[0], int(n.rsplit("|", 1)[1]))] for n in name])
        for d in range(X.shape[1]):
            for p in range(X.shape[2]):
                if blocks and f"{d}.{p}" not in blocks: continue
                M = np.zeros((len(index), X.shape[3]), np.float32); np.add.at(M, row, np.asarray(X[:, d, p], np.float32)); B.append(M / np.maximum(np.bincount(row, minlength=len(index)), 1)[:, None])
    return index, B
def pairs_of(index, sets):
    """Differences right - wrong of the same task: rows, task, weight (every task of a set has the total weight 1)."""
    P = []
    for g in dict.fromkeys(g for g, _ in index):
        s, t = g.split("|"); r = truth(g); res = META[g]["results"]
        if s not in sets or (s == "test" and META[g]["own"]) or r not in res: continue  # short test descriptions have no label
        a = index.get((g, res.index(r))); w = [index[(g, i)] for i in range(len(res)) if i != res.index(r) and (g, i) in index]
        if a is None: continue
        P += [(a, b, t, s, 1 / len(w)) for b in w]
    return P
def solve(K, w, lam): return torch.linalg.solve(K + lam * torch.diag(1 / w), torch.ones(len(w), dtype=K.dtype))
def run(index, B, sets, quiet=False):
    P = pairs_of(index, sets); a, b = (np.array([p[i] for p in P]) for i in (0, 1)); task = np.array([p[2] for p in P]); w = np.array([p[4] for p in P]); w = w / w.mean(); K = np.zeros((len(P), len(P)), np.float32); X_ = np.zeros((len(P), len(index)), np.float32)
    for M in B:
        D = M[a] - M[b]; s = D.std(0) + 1e-6; D = torch.from_numpy(D / s / math.sqrt(M.shape[1] * len(B))); K += (D @ D.T).numpy(); X_ += (D @ torch.from_numpy(M / s / math.sqrt(M.shape[1] * len(B))).T).numpy()
    K, X_ = torch.from_numpy(K).double(), torch.from_numpy(X_).double(); w_ = torch.from_numpy(w).double(); T = sorted({g.split("|")[1] for g, _ in index}); fold = {t: i % 10 for i, t in enumerate(RNG.permutation(T))}; f = np.array([fold[t] for t in task]); out = np.zeros(len(index)); of_pair = np.zeros(len(P)); of_index = np.array([fold[g.split("|")[1]] for g, _ in index]); picks = []
    for k in range(10):
        tr = np.where(f != k)[0]; best = None
        for lam in LAMS:
            score = np.zeros(len(tr))
            for q in range(4):
                te_, tr_ = np.where(f[tr] % 4 == q)[0], np.where(f[tr] % 4 != q)[0]
                if not len(te_): continue
                i, j = tr[tr_], tr[te_]; al = solve(K[i][:, i], w_[i], lam); score[te_] = (K[j][:, i] @ al).numpy()
            right = float((w[tr] * ((score > 0) + (score == 0) / 2)).sum() / w[tr].sum())
            if best is None or right > best[0]: best = (right, lam, score)
        picks.append(best[1]); al = solve(K[tr][:, tr], w_[tr], best[1]); v = (X_[tr].T @ al).numpy()
        z, y = np.concatenate([best[2], -best[2]]), np.concatenate([np.ones(len(tr)), np.zeros(len(tr))]); c = 1.0; ww = np.concatenate([w[tr], w[tr]])  # slope of the probability, from the inner folds
        for _ in range(50): p = 1 / (1 + np.exp(-np.clip(c * z, -30, 30))); g, h = (ww * (p - y) * z).sum() + 1e-3 * c, (ww * p * (1 - p) * z * z).sum() + 1e-3; c -= g / h
        m = of_index == k; out[m] = v[m] * c; te = f == k; of_pair[te] = (K[np.where(te)[0]][:, tr] @ al).numpy() * c
    rows = {s: np.array([p[3] == s for p in P]) for s in sets}
    if not quiet: print(f"  {len(P)} pairs of {len(set(task))} tasks; regularisation {picks}; right result above a wrong one of the same task: " + ", ".join(f"{s} {(w[r] * (of_pair[r] > 0)).sum() / w[r].sum():.3f}" for s, r in rows.items() if r.any()))
    return out
def compare(index, value, name, quiet=False):
    """Separation of the comparisons of version 92: P(difference is larger where the new result is right). Returns {mode: {comparison: difference}}."""
    D, line = {}, []
    for m in ("orig", "style", "test"):
        D[m] = {}; G = {}
        for k, c in C[m].items():
            t = k.split("|")[0]; g = f"{m}|{t}"
            if g not in META: continue
            res = META[g]["results"]; x, o = K34(c["new"]), K34(c["old"])
            if x in res and o in res and (g, res.index(x)) in index and (g, res.index(o)) in index: D[m][k] = float(value[index[(g, res.index(x))]] - value[index[(g, res.index(o))]])
        for k, d in D[m].items():
            t = k.split("|")[0]; x, o = K34(C[m][k]["new"]), K34(C[m][k]["old"])
            if m == "test":
                if t not in READ or C[m][k]["own"]: continue
                a, b = C[m][k]["new"] in OK[t], C[m][k]["old"] in OK[t]; n = "reading"
            else: r = V.K(L[m][t]["ref"]); a, b = x == r, o == r; n = m
            if a != b:
                for z in (n, n + " clean") if m == "orig" else (n,):
                    if z.endswith("clean") and t in BE: continue
                    G.setdefault(z, ([], []))[0 if a else 1].append(d)
        line += [f"{z} {auc(*v):.3f} ({len(v[0])}/{len(v[1])})" for z, v in G.items()]
    if not quiet: print(f"{name}: comparisons: " + ", ".join(line), flush=True)
    return D
if __name__ == "__main__":
    if ARG340[0].startswith("rm="):
        for file in ARG340[0][3:].split(","):
            R = json.load(open(file)); index, S = {}, {}
            for i, v in R.items(): g, r, _ = i.rsplit("|", 2); S.setdefault((g, int(r)), []).append(v)
            index = {k: n for n, k in enumerate(S)}
            for how, fn in (("mean", np.mean), ("best", np.max)):
                value = np.array([fn(v) for v in S.values()]); P = pairs_of(index, ("orig", "style", "tshort", "test")); print(file, how, "| right above wrong of the same task:", ", ".join(f"{s} {sum(p[4] * (value[p[0]] > value[p[1]]) for p in P if p[3] == s) / sum(p[4] for p in P if p[3] == s):.3f}" for s in ("orig", "style", "tshort", "test"))); compare(index, value, f"  {how}")
        sys.exit()
    if ARG340[0] == "selftest":  # artificial states: noise + a weak direction for right results
        ids = [i for l in open(H34 / "in340_bare.jsonl") for i in json.loads(l)["ids"]]; rs = np.random.RandomState(1); u = rs.randn(64); X = rs.randn(len(ids), 1, 1, 64).astype(np.float16)
        for n, i in enumerate(ids):
            g, r, _ = i.rsplit("|", 2)
            if META[g]["results"][int(r)] == truth(g): X[n, 0, 0] += (0.8 * u / np.linalg.norm(u)).astype(np.float16) * float(os.environ.get("SIGNAL", 1))
        S = "/tmp/claude-1037/s/880155380459/scratchpad/self340"; np.save(S + ".npy", X); json.dump({"ids": ids}, open(S + ".json", "w")); ARG340[0] = S
    sets = OPT.get("sets", "orig,style,tshort,test").split(","); blocks = None if OPT.get("blocks", "all") == "all" else OPT["blocks"].split(","); index, B = results(ARG340[0].split(","), blocks); print(f"{ARG340[0]} | sets {sets} | {len(B)} blocks, {len(index)} results", flush=True); value = run(index, B, sets); D = compare(index, value, "states")
    if "out" in OPT:
        for m in D:
            comp = json.load(open(O34 / f"v89nb/cache/comp_{m}{BASE34}.json"))
            for k, d in D[m].items(): comp[k]["states"] = round(2 / (1 + math.exp(-max(-30, min(30, d)))) - 1, 4)
            f = O34 / f"v89nb/cache/comp_{m}{OPT['out']}.json"; f.write_text(json.dumps(comp)); (O34 / f"v89nb/cache/duels_{m}{OPT['out']}.json").write_text("{}")
        print("written:", OPT["out"], {m: len(D[m]) for m in D})
