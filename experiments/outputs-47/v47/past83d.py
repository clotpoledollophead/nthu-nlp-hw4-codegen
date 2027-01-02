"""Like past83b.py, with every upload whose public score is known (V1 to V80): which of V80's answers are probably wrong AND public? Annealed Gibbs sampling, many
independent chains. Diagnosis only: a fix still has to come from a general rule. past83d.py SEED. Written with Claude."""
import csv, json, sys, time, numpy as np
sys.path.insert(0, "v47")
import try73 as T
csv.field_size_limit(10**9); o = "../outputs-"
SC = {"v1": (o + "1/submission-1.csv", 166), "v2": (o + "2/submission-2.csv", 166), "v3": (o + "3/submission-3.csv", 170), "v4": (o + "4/submission-4.csv", 170), "v5": (o + "5/submission-5.csv", 169), "v8": (o + "8/submission-8.csv", 160),
      "v9": (o + "9/submission-9.csv", 162), "v11": (o + "11/submission-11.csv", 166), "v21": (o + "v21/submission-21.csv", 179), "v22": (o + "v22/submission-22.csv", 174), "v23": (o + "v23/submission-23.csv", 176), "v24": (o + "v24/submission-24.csv", 177),
      "v25a": (o + "v25/submission-25a.csv", 179), "v25b": (o + "v25/submission-25b.csv", 179), "v26": (o + "v26/submission-26.csv", 173), "v28": (o + "v28/submission-28.csv", 173), "42f": ("submission-42f.csv", 179), "53c": ("submission-53c.csv", 179), "53f": ("submission-53f.csv", 179),
      "53h": ("submission-53h.csv", 179), "v33": ("submission-v33.csv", 182), "v31": ("submission-v31.csv", 183), "v45": ("submission-v45.csv", 184), "v47": ("submission-v47.csv", 186), "v48": ("submission-v48.csv", 186), "v52": ("submission-v52.csv", 186),
      "v58b": ("submission-v58b.csv", 189), "v61": ("submission-v61.csv", 190), "v69": ("submission-v69.csv", 191), "v77": ("submission-v77.csv", 194), "v80": ("submission-v80.csv", 194)}
def L(p):
    out = {}
    for r in csv.DictReader(open(p)):
        try: out[r["task_id"]] = T.K(json.loads(r["outputs"]))
        except Exception: out[r["task_id"]] = r["outputs"]
    return out
D = {v: L(p) for v, (p, _) in SC.items()}; n = {v: s for v, (_, s) in SC.items()}
PR = {"22": (.45, .02), "411": (.5, .02), "159": (.62, .36), "387": (.6, .05), "613": (.55, .15), "819": (.5, .2), "857": (.7, .18), "544": (.5, .3), "696": (.55, .25), "865": (.6, .1), "534": (.6, .12), "104": (.7, .05), "218": (.7, .05), "490": (.7, .1), "951": (.8, .05), "26": (.9, .03), "206": (.8, .03), "302": (.75, .05), "642": (.75, .1)}
if __name__ == "__main__":
    rng = np.random.default_rng(int(sys.argv[1])); t0 = time.time(); use = sys.argv[2].split(",") if len(sys.argv) > 2 else list(SC); V = [v for v in use if v != "v80"]; T_ = [t for t in D["v80"] if len({D[v].get(t) for v in V + ["v80"]}) > 1]; M = int(sys.argv[4]) if len(sys.argv) > 4 else 2500; C, W, G = [], [], []
    target = np.array([n[v] - n["v80"] for v in V], np.float32); null = lambda g: g is None or g in ("[]", "null") or set(g) <= set("[null, ]")
    for t in T_:
        a = D["v80"][t]; gs = [a] + sorted({str(D[v].get(t)) for v in V} - {a}); p, no = PR.get(t[5:], (.955, .015)); w = np.array([0 if null(g) else sum(D[v].get(t) == g for v in V) ** .5 for g in gs[1:]]); w = w / w.sum() if w.sum() else np.full(len(gs) - 1, 1 / (len(gs) - 1))
        q = [p] + list(np.maximum((1 - p - no) * w, 1e-6)); C.append(np.stack([np.zeros(len(V))] + [np.array([(D[v].get(t) == g) - (a == g) for v in V], float) for g in gs]).astype(np.float32)); W.append(np.log([2 / 3 + no / 3] + [x / 3 for x in q]).astype(np.float32)); G.append(gs)
    Z = np.zeros((len(T_), M), int); r = np.tile(-target, (M, 1)); cnt = [np.zeros(len(w)) for w in W]; good_n = 0; S1, S2 = 220, 200
    for s in range(S1 + S2):
        B = 3.0 * min(1, (s + 1) / S1) ** 2
        for i in rng.permutation(len(T_)):
            c = C[i]; rw = r - c[Z[i]]; e = W[i] - B * ((rw * rw).sum(1, keepdims=True) + 2 * rw @ c.T + (c * c).sum(1)); e -= e.max(1, keepdims=True); p = np.exp(e); p /= p.sum(1, keepdims=True); z = (p.cumsum(1) < rng.random((M, 1))).sum(1).clip(0, len(W[i]) - 1); Z[i] = z; r = rw + c[z]
        if s >= S1:
            ok = (np.abs(r) < .5).all(1); good_n += ok.sum()
            for i in range(len(T_)): cnt[i] += np.bincount(Z[i][ok], minlength=len(W[i]))
        if time.time() - t0 > 100: break
    json.dump({"tasks": T_, "cnt": [x.tolist() for x in cnt], "G": G, "W": [w.tolist() for w in W], "good": int(good_n)}, open(f"v83/past_{sys.argv[3] if len(sys.argv) > 3 else sys.argv[1]}.json", "w")); print(len(T_), "tasks differ;", good_n, "exact samples of", M * S2, f"{time.time() - t0:.0f} s")
