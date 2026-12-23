"""E258-E260: one score per comparison pair from several kinds of evidence, each between -1 (V87's result is right) and +1 (the other one). Every argument is a group of signals joined by +; the signals of a group are averaged
first, then the groups, with equal weights (rule of 12-24, before the results of E258/E260). Signals: free = E242c's analyses, verdicts re-read in the positive form (E254b); force = the same with the negative wording; short, cards,
long (E258); prog = with the two programs (E260); pick = share of E255's picks for the other result minus the share for V87's; shift = how far the rule cards move Coder-7B towards the other result (shift257.py); think = E259;
plain = plain continuations (plain258.py).
Writes stack_test.jsonl and stack_lab.jsonl for eval254.py (rule: mean >= 0.25). Usage: stack258.py free+short+prog+cards+long pick shift. Written with Claude."""
import json, os, sys
O = os.path.abspath(".."); FILE = {"free": "e254/pos", "force": "e254/force", "short": "e258/jshort", "cards": "e258/jcards", "long": "e256/cj", "prog": "e258/jprog", "shift": "e257/shift257", "think": "e259/score_reasoning", "plain": "e258/plain258", "cards268": "e268/j268", "hand": "e270/h50"}; groups = [a.split("+") for a in sys.argv[1:]]; P = {}
for f in ("test_rw", "test_all", "lab", "lab2"): P.update(json.load(open(f"{O}/e242/{f}.jsonl.pairs.json")))
SIG = {}
for n in {n for g in groups for n in g} - {"pick"}:
    T = {}
    for part in ("test", "lab"):
        for r in map(json.loads, open(f"{O}/{FILE[n]}_{part}.jsonl")):
            k, order = r["id"].rsplit("|", 1); T.setdefault(k, []).extend((q["a"] - q["b"]) * (1 if order == "vo" else -1) for q in r["p"])
    SIG[n] = {k: sum(v) / len(v) for k, v in T.items()}
if any("pick" in g for g in groups):
    sys.argv = sys.argv[:1]; here = os.getcwd(); sys.path.insert(0, O + "/e248"); os.chdir(O + "/e248"); from eval248 import V
    os.chdir(here); D = json.load(open(f"{O}/e255/share255.json")); SIG["pick"] = {k: d.get(V.K(P[k]["other"]), 0) - d.get(V.K(P[k]["v87"]), 0) for k in P if (d := D.get("|".join(k.split("|")[:2]))) is not None}
mean = lambda x: sum(x) / len(x); S = {}; first = set(SIG[groups[0][0]])  # the first signal covers every pair; the others of its group may be missing
for k in first:
    g = [mean([SIG[n][k] for n in G if k in SIG[n]]) for G in groups if any(k in SIG[n] for n in G)]; S[k] = mean(g)
print(len(S), "pairs, signals", {n: len(s) for n, s in SIG.items()})
for part in ("test", "lab"):
    with open(f"stack_{part}.jsonl", "w") as f:
        for k, s in S.items():
            if (k.split("|")[0] == "test") == (part == "test"): f.write(json.dumps({"id": f"{k}|vo", "p": [{"a": (1 + s) / 2, "b": (1 - s) / 2, "both": 0, "neither": 0}]}) + "\n")
