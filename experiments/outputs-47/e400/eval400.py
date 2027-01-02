"""E400, rule 1: does the mean of the judge's verdicts at several points of its text (after 0, 300, 600 tokens and at the end) separate right from wrong results better than the verdict at the end alone? For the comparison with rules (J) and the one with solved examples (EP). Practice set (filtered, without the five doubtful labels) and
labelled short descriptions (without the rule tasks); bootstrap over tasks. Usage: DROP=... eval400.py FILE. Written with Claude."""
import os, sys, json; FILE4 = os.path.abspath(sys.argv[1]); H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7); __file__ = f"{O7}/e396/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\":")[0], "count396", "exec"), globals())
import numpy as np
from collections import defaultdict
READ = defaultdict(dict)
for l in open(FILE4):
    r = json.loads(l); m, kind, f, key, order, n, k = r["id"]; READ[(m, kind, f, key, order)][(n, k)] = r["p"]
FILES4 = {"J": lambda m: [f"dump_with_rules_{m}_dj.jsonl", f"dump_without_rules_{m}_dj.jsonl"], "EP": lambda m: [f"dump_with_precedents_{m}_{'xpr' if m == 'short2' else 'pr'}.jsonl"]}; POINTS4 = (0, 300, 600, "end")
VAL = defaultdict(lambda: defaultdict(list)); d4 = lambda p, order: (p["b"] - p["a"]) * (1 if order == "old first" else -1)
for m in ("short2", "orig"):
    for kind in ("J", "EP"):
        for f in FILES4[kind](m):
            for l in open(f"{O7}/v89nb/cache/{f}"):
                r = json.loads(l); key, order = r["key"].rsplit("|", 1); got = READ.get((m, kind, f.split("_" + m)[0], key, order))
                if not got: continue
                for n, p in enumerate(r["p"]):
                    end = d4(p, order); VAL[(m, kind, key)]["end"].append(end)
                    for k in (0, 300, 600): q = got.get((0 if k == 0 else n, k)); VAL[(m, kind, key)][k].append(d4(q, order) if q else end)  # a text that ended before this point keeps its own verdict
mean4 = lambda v: sum(v) / len(v)
def fast(y, s): p, q = s[y], s[~y]; d = p[:, None] - q[None]; return ((d > 1e-9) + .5 * (abs(d) <= 1e-9)).mean()
def lo4(x): x = min(max(x, -.98), .98); return math.log((1 + x) / (1 - x))
X4, SKIPPED = [], []
for m in ("short2", "orig"):
    for t, k, y, J, P, T, tot in rows(m):
        if y not in ("right", "wrong") or (m == "orig" and t in BE): continue
        if any(not VAL[(m, kind, k)]["end"] for kind in ("J", "EP")): SKIPPED.append((m, k, y)); continue  # no stored text
        v = {kind: {p: mean4(VAL[(m, kind, k)][p]) for p in POINTS4} for kind in ("J", "EP")}; X4.append((m, t, y == "right", v, P, J))
rng = np.random.default_rng(400); PASS = []
def compare(name, f0, f1, count=True):
    gains, se = {}, {}; out = []
    for M in (("short2",), ("orig",), ("short2", "orig")):
        Z = [r for r in X4 if r[0] in M]; ts = sorted({(r[0], r[1]) for r in Z}); ix = {t: [j for j, r in enumerate(Z) if (r[0], r[1]) == t] for t in ts}; y = np.array([r[2] for r in Z]); a0, a1 = np.array([f0(r) for r in Z]), np.array([f1(r) for r in Z]); B = []
        for _ in range(500):
            j = np.concatenate([ix[ts[h]] for h in rng.integers(0, len(ts), len(ts))])
            if y[j].any() and not y[j].all(): B.append(fast(y[j], a1[j]) - fast(y[j], a0[j]))
        g = fast(y, a1) - fast(y, a0); gains["+".join(M)], se["+".join(M)] = g, float(np.std(B)); out.append(f"{fast(y, a0):.3f} -> {fast(y, a1):.3f} ({g:+.3f} +- {np.std(B):.3f})")
    ok = gains["short2+orig"] >= .02 - 1e-9 and gains["short2+orig"] > se["short2+orig"] and min(gains["short2"], gains["orig"]) >= -.01
    if count and ok: PASS.append((gains["short2+orig"], name))
    print(f"{name:34}", " | ".join(out), "PASSED" if count and ok else "")
print(f"{len(X4)} comparisons, {sum(r[2] for r in X4)} right (without stored texts: {len(SKIPPED)}, of these right {sum(y == 'right' for *_, y in SKIPPED)}) | practice | labelled | both")
for kind in ("J", "EP"):
    e = lambda r, kind=kind: r[3][kind]["end"]
    for p in (0, 300, 600): compare(f"{kind}: verdict after {p} tokens only", e, lambda r, kind=kind, p=p: r[3][kind][p], count=False)
    compare(f"{kind}: mean of 300, 600, end", e, lambda r, kind=kind: mean4([r[3][kind][p] for p in (300, 600, "end")])); compare(f"{kind}: mean of 0, 300, 600, end", e, lambda r, kind=kind: mean4([r[3][kind][p] for p in POINTS4]))
print("rule 1:", "passed by " + ", ".join(n for _, n in sorted(PASS, reverse=True)) if PASS else "not passed")
base = lambda r: lo4(r[4]) + SAME * lo4(r[3]["J"]["end"]); print("in sums with the plain programs (information only):")
compare("P + J end -> P + J mean of 4", base, lambda r: lo4(r[4]) + SAME * lo4(mean4([r[3]["J"][p] for p in POINTS4])), count=False); compare("P + J end -> P + J end + J at 0", base, lambda r: lo4(r[4]) + SAME * (lo4(r[3]["J"]["end"]) + lo4(r[3]["J"][0])), count=False); compare("P + J end -> P + J end + EP mean", base, lambda r: lo4(r[4]) + SAME * (lo4(r[3]["J"]["end"]) + lo4(mean4([r[3]["EP"][p] for p in POINTS4]))), count=False)
for r in sorted((r for r in X4 if r[2]), key=lambda r: r[3]["J"]["end"]): print(f"  {r[1][5:]}{'' if r[0] == 'short2' else 'o'} J " + " ".join(f"{r[3]['J'][p]:+.2f}" for p in POINTS4) + " EP " + " ".join(f"{r[3]['EP'][p]:+.2f}" for p in POINTS4) + f" P {r[4]:+.2f}")
sys.exit(0 if PASS else 1)
