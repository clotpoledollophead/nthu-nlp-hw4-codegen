"""E257: how far the rule cards move Coder-7B towards the other result of a comparison pair: (share of its programs with that result, with cards minus without) minus the same for V87's result. Independent of the judge, because
no comparison is asked. Writes shift257_test.jsonl / shift257_lab.jsonl for eval254.py and prints the separation, also together with the judge. Usage: shift257.py [KIND of outs257.json, default C2; strict = the stricter card choice]. Written with Claude."""
import sys, os, json; KIND = sys.argv[1] if len(sys.argv) > 1 else "C2"; sys.argv = sys.argv[:1]; O = os.path.abspath(".."); H = os.getcwd(); sys.path.insert(0, O + "/e248"); os.chdir(O + "/e248"); from eval248 import *
PR = {k: v for p in ("test_rw", "test_all", "lab", "lab2") for k, v in json.load(open(f"{O}/e242/{p}.jsonl.pairs.json")).items()}; lm = json.load(open(f"{O}/e247/split247lm.json")); D = json.load(open(f"{H}/outs257.json")); P1 = json.load(open(f"{O}/e221/pool221.json"))
old = lambda s, t: (V.TEST[t] if s == "test" else P1[t] if s == "orig" else V.VAL[t])["c7"]; sh = lambda L, k: sum(V.K(o) == k for o in L if o) / max(1, len(L)); S = {}; KINDS = json.load(open(f"{H}/kinds257.json"))
for k, p in PR.items():
    s, t, _ = k.split("|"); new = D.get(f"{KIND}|{s}|{t}|0")
    if KIND == "strict":  # the stricter card choice: its own programs, the first run where the cards stayed the same, no movement where no card fits any more
        w = KINDS.get(f"{s}|{t}"); new = D.get(f"S2|{s}|{t}|0") if w == "new" else D.get(f"C2|{s}|{t}|0") if w == "same" else old(s, t) if w == "none" else None
    if new and (s != "test" or lm["test"][t] < lm["cut"]): a, b = V.K(p["v87"]), V.K(p["other"]); S[k] = (sh(new, b) - sh(old(s, t), b)) - (sh(new, a) - sh(old(s, t), a))
for part in ("test", "lab"):
    with open(f"{H}/shift257_{part}.jsonl", "w") as f:
        for k, s in S.items():
            if (k.split("|")[0] == "test") == (part == "test"): s = max(-1, min(1, s / 2)); f.write(json.dumps({"id": f"{k}|vo", "p": [{"a": (1 + s) / 2, "b": (1 - s) / 2, "both": 0, "neither": 0}]}) + "\n")
J = {}
for f in ("force_test", "force_lab"):
    for r in map(json.loads, open(f"{O}/e254/{f}.jsonl")):
        k, o = r["id"].rsplit("|", 1); J.setdefault(k, []).extend((q["a"] - q["b"]) * (1 if o == "vo" else -1) for q in r["p"])
J = {k: sum(v) / len(v) for k, v in J.items()}; REF = {t: V.K(json.loads(v) if isinstance(v, str) else v) for t, v in json.load(open(f"{O}/e221/refs221.json")).items()} if os.path.exists(f"{O}/e221/refs221.json") else None
def auc(x, y): return sum((a > b) + .5 * (a == b) for a in x for b in y) / max(1, len(x) * len(y))
side = {k: (V.K(PR[k]["v87"]) in OK[t], V.K(PR[k]["other"]) in OK[t]) for k in S if k.startswith("test") and (t := k.split("|")[1]) in OK and OK[t]}; good = [k for k, s in side.items() if s == (False, True)]; bad = [k for k, s in side.items() if s == (True, False)]
print(len(S), "pairs; reading list: right challengers", len(good), "V87 right", len(bad)); print("separation: shift %.3f, judge %.3f" % (auc([S[k] for k in good], [S[k] for k in bad]), auc([J[k] for k in good if k in J], [J[k] for k in bad if k in J])), "; judge + c x shift:", ", ".join(f"{c}: {auc([J[k] + c * S[k] for k in good if k in J], [J[k] + c * S[k] for k in bad if k in J]):.3f}" for c in (.25, .5, 1, 2)))
print("right challengers:", ", ".join(f"{k.split('|')[1][5:]} shift {S[k]:+.2f} judge {J.get(k, 0):+.2f}" for k in good)); top = sorted((k for k in S if k in side), key=lambda k: -(J.get(k, -1) + S[k]))[:22]; print("top by judge + shift:", ", ".join(f"{k.split('|')[1][5:]}{'*' if k in good else ''} {J.get(k, 0):+.2f}{S[k]:+.2f}" for k in top))
