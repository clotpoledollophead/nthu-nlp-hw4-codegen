"""E240: the plain-completion column of V88's vote in other forms: raw7b (E233), P1 (same prompts, new seed), P2 (docstring form), PM (many examples), alone, instead of raw7b, and together (mean of
the shares or one column each), always with the four votes and the letters after solved picks (W, M, MS). Nested check as in E239: the combination with the lowest loss on the other tasks answers a
task; it must be above 225 (223 before the import repair of 12-23 20:10) to change V88's definition. Usage: eval240.py. Written with Claude."""
import sys; sys.path.insert(0, "../e233")
from simple238 import *
sys.path.insert(0, "../e241"); import fix241 as F; from imports241 import add_imports
import eval233 as Q3, re, json
from pathlib import Path as _P
HX = _P(__file__).resolve().parent; HEAD = {json.loads(l)["id"]: json.loads(l)["text"] for l in open(HX / "P2_in.jsonl")}
def code(kind, i, x):
    if kind != "P2": return re.split(r"\n(?:# (?:Task|Function|Call):|```)", x)[0].strip("\n")
    h = HEAD[i]; return h[h.rindex("\ndef ") + 1:] + x.rstrip() + "\n"
def outs240(kind, model="7b"):
    store = HX / f"outs_{kind}_{model}.json"
    if not store.exists():
        D = [(r["id"], [add_imports(code(kind, r["id"], x)) for x in r["texts"]]) for r in map(json.loads, open(HX / f"{kind}_{model}.jsonl"))]; jobs = sorted({(*i.split("|")[1:], c) for i, L_ in D for c in L_}); outs = dict(zip(jobs, Q3.g["sandbox_pool"].map(lambda j: Q3.g["collect_outputs"](Q3.ROWS[j[0]][j[1]], j[2]), jobs))); S = {}
        for i, L_ in D: _, s, t = i.split("|"); S.setdefault(s, {})[t] = [outs[s, t, c] for c in L_]
        json.dump(S, open(store, "w"))
    return json.load(open(store))
join = lambda *D: {s: {t: [o for d in D for o in d[s].get(t, [])] for t in D[0][s]} for s in D[0]}
def run1(a):
    name, seed = a; r, s = COMB[name]; w, se, loss, ok, kn = cv6(r, [], s, None if seed is None else random.Random(seed)); return name, seed, sum(total(ok).values()), float(np.mean(list(loss.values()))), loss, ok, kn, w
if __name__ == "__main__":
    K = {"raw7b": F.fixed("7b"), **{k: outs240(k) for k in ("P1", "P2", "PM") if (HX / f"{k}_7b.jsonl").exists() and sum(1 for _ in open(HX / f"{k}_7b.jsonl")) == 280}}; G, P = parts(); PX = [average([G["let_W"], G["many_M"], G["many_MS"]])]
    for k, d in K.items(): print(f"  {k:6s} alone:", {s: f"{sum(Q3.maj(d[s][t]) == Q3.RIGHT[s][t] for t in Q3.POOL[s])}, at least once {sum(Q3.RIGHT[s][t] in {V.K(o) for o in d[s][t] if o} for t in Q3.POOL[s])}" for s in Q3.POOL})
    COMB = {"votes": ([], []), "V88 now: raw7b": ([K["raw7b"]], PX), **{k: ([K[k]], PX) for k in K if k != "raw7b"}, "no plain": ([], PX)}
    if "P1" in K: COMB["raw7b and P1 joined"] = ([join(K["raw7b"], K["P1"])], PX)
    for k in ("P2", "PM"):
        if k in K: COMB[f"raw7b and {k} joined"] = ([join(K["raw7b"], K[k])], PX); COMB[f"raw7b, {k} as two columns"] = ([K["raw7b"], K[k]], PX)
    if len(K) == 4: COMB["all joined"] = ([join(*K.values())], PX)
    with get_context("fork").Pool(12) as p: Z = p.map(run1, [(n, None) for n in COMB], chunksize=1)
    b = Z[0]
    for n, _, tot, l, loss, ok, kn, w in Z: x = [loss[k] - b[4][k] for k in loss]; T = total(ok); print(f"  {n:32s} {T} both {tot} | loss {np.mean(x):+.3f} +- {np.std(x) / len(x) ** .5:.3f} | affected {len(kn)}: {' '.join(sorted((t[5:] for t in kn), key=int))} | weights {w.round(2).tolist()}")
    ok, pick = {}, Counter()
    for t in {t for _, t in b[4]}: c = min(Z, key=lambda z: np.mean([v for k, v in z[4].items() if k[1] != t])); pick[c[0]] += 1; [ok.__setitem__(k, v) for k, v in c[5].items() if k[1] == t]
    T = total(ok); print("NESTED", T, "both", sum(T.values()), dict(pick), "| changes V88's definition:", sum(T.values()) > 225)
