"""E272: the signals of a comparison pair combined as independent witnesses (their log-odds are added) instead of averaged. Weakness of the averages in E254-E263: a judge that is sure (-0.99) and one that is unsure (-0.4) lie only
0.6 apart, so strong evidence of another kind (most plain continuations give the other result) cannot win against an unsure judge without also winning against a sure one. Every signal s in [-1, 1] is read as the probability
p = (1 + s) / 2 that the challenger is right, limited to [EPS, 1 - EPS]; the groups' log-odds are added with weight 1 (no weight is fitted). Output score = 2 * P - 1 of the sum, so 0.25 = odds 1.7 : 1 and 0.5 = odds 3 : 1.
Usage: odds272.py OUT_PREFIX EPS GROUP GROUP ... (names of stack258.py; + inside a group = average first) -> OUT_PREFIX_test.jsonl, OUT_PREFIX_lab.jsonl. Written with Claude."""
import json, math, os, sys
OUT, EPS, groups = os.path.abspath(sys.argv[1]), float(sys.argv[2]), [a.split("+") for a in sys.argv[3:]]; HO = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(HO); P = {}
src = open(f"{O}/e258/stack258.py").read(); FILE = eval(src[src.index("FILE = {") + 7:src.index("}", src.index("FILE = {")) + 1])
FILE.update({"hand_a": "e270/h_a", "hand_b": "e270/h_b", "hand_ab": "e270/h_ab", "hand_all": "e270/h_all", "reword": "e271/r271", "think268": "e268/t", "prag": "e275/w", "read": "e274/r", "rev": "e273/v_q35_7b_q3", "rev35": "e273/v_q35", "free2": "e280/free", "R2a": "e278/v_a", "RRadef": "e278/v_adef", "RRde": "e278/v_de", "RRa": "e278/v_a", "RRe": "e278/v_e", "RRdf": "e278/v_df", "RRf": "e278/v_f", "RRd": "e278/v_d", "Rnb": "e278/v_nb", "R2b": "e278/v_b", "R2ab": "e278/v_ab", "R2c": "e278/v_c", "R2e": "e278/v_e", "R2ce": "e278/v_ce", "write": "e277/x"})
for f in ("test_rw", "test_all", "lab", "lab2"): P.update(json.load(open(f"{O}/e242/{f}.jsonl.pairs.json")))
SIG = {}
for n in {n for g in groups for n in g} - {"pick"}:
    T = {}
    for part in ("test", "lab"):
        for r in map(json.loads, open(f"{O}/{FILE[n]}_{part}.jsonl")):
            k, order = r["id"].rsplit("|", 1); T.setdefault(k, []).extend((q["a"] - q["b"]) * (1 if order == "vo" else -1) for q in r["p"])
    SIG[n] = {k: sum(v) / len(v) for k, v in T.items()}
if any("pick" in g for g in groups):
    sys.argv = sys.argv[:1]; sys.path.insert(0, O + "/e248"); os.chdir(O + "/e248"); from eval248 import V
    D = json.load(open(f"{O}/e255/share255.json")); SIG["pick"] = {k: d.get(V.K(P[k]["other"]), 0) - d.get(V.K(P[k]["v87"]), 0) for k in P if (d := D.get("|".join(k.split("|")[:2]))) is not None}
mean = lambda x: sum(x) / len(x); S = {}
for k in SIG[groups[0][0]]:
    L = 0
    for G in groups:
        v = [SIG[n][k] for n in G if k in SIG[n]]
        if v: p = min(1 - EPS, max(EPS, (1 + mean(v)) / 2)); L += math.log(p / (1 - p))
    S[k] = math.tanh(L / 2)
print(len(S), "pairs, signals", {n: len(s) for n, s in SIG.items()})
for part in ("test", "lab"):
    with open(f"{OUT}_{part}.jsonl", "w") as f:
        for k, s in S.items():
            if (k.split("|")[0] == "test") == (part == "test"): f.write(json.dumps({"id": f"{k}|vo", "p": [{"a": (1 + s) / 2, "b": (1 - s) / 2, "both": 0, "neither": 0}]}) + "\n")
