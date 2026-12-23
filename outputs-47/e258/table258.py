"""E258-E260: all signals side by side for the pairs that matter on the reading list (right challengers, and the pairs where V87 is right but the mean favours the other result), and the separation (AUC) of every signal and of
means of groups. For analysis only: my blind verdicts are used to compare whole methods, never to set weights or single answers. Usage: table258.py [rows]. Written with Claude."""
import json, os, sys
N = int(sys.argv[1]) if len(sys.argv) > 1 else 22; sys.argv = sys.argv[:1]; here = os.getcwd(); O = os.path.abspath(".."); sys.path.insert(0, O + "/e248"); os.chdir(O + "/e248"); from eval248 import *
os.chdir(here); FILE = {"free": "e254/pos", "force": "e254/force", "short": "e258/jshort", "prog": "e258/jprog", "cards": "e258/jcards", "long": "e256/cj", "shift": "e257/shift257", "think": "e259/score_reasoning"}; P = {}
for f in ("test_rw", "test_all", "lab", "lab2"): P.update(json.load(open(f"{O}/e242/{f}.jsonl.pairs.json")))
lm = json.load(open(f"{O}/e247/split247lm.json")); SIG = {}
for n, f in FILE.items():
    T = {}
    for part in ("test", "lab"):
        p = f"{O}/{f}_{part}.jsonl"
        for r in map(json.loads, open(p)) if os.path.exists(p) else ():
            k, order = r["id"].rsplit("|", 1); T.setdefault(k, []).extend((q["a"] - q["b"]) * (1 if order == "vo" else -1) for q in r["p"])
    if T: SIG[n] = {k: sum(v) / len(v) for k, v in T.items()}
if os.path.exists(f"{O}/e255/share255.json"): D = json.load(open(f"{O}/e255/share255.json")); SIG["pick"] = {k: d.get(V.K(P[k]["other"]), 0) - d.get(V.K(P[k]["v87"]), 0) for k in P if (d := D.get("|".join(k.split("|")[:2]))) is not None}
if "free" in SIG: SIG.pop("force", None)
side = {k: (V.K(P[k]["v87"]) in OK[t], V.K(P[k]["other"]) in OK[t]) for k in P if k.startswith("test") and (t := k.split("|")[1]) in OK and OK[t] and lm["test"][t] < lm["cut"]}; good = [k for k, s in side.items() if s == (False, True)]; bad = [k for k, s in side.items() if s == (True, False)]
mean = lambda x: sum(x) / len(x); J = [n for n in ("free", "force", "short", "prog", "cards", "long") if n in SIG]; G = {}
for k in side:
    g = [mean(x) for x in ([SIG[n][k] for n in J if k in SIG[n]], *([SIG[n][k]] for n in ("pick", "shift", "think") if n in SIG and k in SIG[n])) if x]
    if g: G[k] = mean(g)
def auc(s): x, y = [s[k] for k in good if k in s], [s[k] for k in bad if k in s]; return f"{sum((a > b) + .5 * (a == b) for a in x for b in y) / max(1, len(x) * len(y)):.3f} ({len(x)}/{len(y)})"
print("separation (right challengers / V87 right):", "; ".join(f"{n} {auc(s)}" for n, s in SIG.items())); print("mean of the pairwise judges", auc({k: mean([SIG[n][k] for n in J if k in SIG[n]]) for k in side if any(k in SIG[n] for n in J)}), "; mean of all groups", auc(G))
names = [*J, *(n for n in ("pick", "shift", "think") if n in SIG)]; print("pair".ljust(16), " ".join(n.rjust(6) for n in names), "  mean"); show = lambda k: print(("* " if k in good else "  ") + k.split("|")[1][5:].rjust(4) + " " + k.split("|")[2].ljust(8), " ".join(f"{SIG[n][k]:+6.2f}" if k in SIG[n] else "   -  " for n in names), f"{G[k]:+6.2f}")
[show(k) for k in sorted((k for k in good if k in G), key=lambda k: -G[k])]; print("highest where V87 is right:"); [show(k) for k in sorted((k for k in bad if k in G), key=lambda k: -G[k])[:N]]
