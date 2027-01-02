"""E264: challengers compared with each other. Weakness of E254-E263: V87's answer is replaced by the challenger with the highest score against V87's result, but in tasks with several challengers a wrong one often has the highest
score although the right one is there too (391, 218). As in ExPairT-LLM (arXiv 2511.10855) every remaining result meets every other one: for each task in which at least two challengers have a first-stage score of at least
-0.25, the best three (by the score after the second stage, if there is one) are compared in pairs with the questions of the second stage (E259: view 1 = results and rule cards, view 2 = both programs), both orders.
The same text for every task. Usage: chal264.py make SCORE_test.jsonl,SCORE_lab.jsonl -> ch_in.jsonl, ch_pairs.json;   chal264.py eval SCORE_test.jsonl,SCORE_lab.jsonl ch_q35.jsonl -> chal_test.jsonl, chal_lab.jsonl
(the scores with the winner between the challengers put on top). Written with Claude."""
import os, sys; ARG4 = [a if a in ("make", "eval") else ",".join(os.path.abspath(p) for p in a.split(",")) for a in sys.argv[1:]]; sys.argv = [sys.argv[0], "none"]; H4_ = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(H4_, "../e259")); sys.path.insert(0, os.getcwd())
from stage259 import *
import itertools
HC = Path(H4_); MOST4, LOW4 = 3, -0.25
def scores(files):
    S = {}
    for p in files.split(","):
        for r in map(json.loads, open(p)): k, o = r["id"].rsplit("|", 1); S.setdefault(k, []).extend((q["a"] - q["b"]) * (1 if o == "vo" else -1) for q in r["p"])
    return {k: sum(v) / len(v) for k, v in S.items()}
def groups(S):
    G4 = defaultdict(list)
    for k, s in S.items():
        if s >= LOW4 and k in T9 and T9[k].get("code") and not (k.startswith("test") and LM9["test"][k.split("|")[1]] >= LM9["cut"]): G4["|".join(k.split("|")[:2])].append((s, k))
    return {t: [k for _, k in sorted(L, reverse=True)[:MOST4]] for t, L in G4.items() if len(L) > 1}
def typed(row, code, i):
    r = json.loads((g["run_in_sandbox"](["-c", g["CALL_RUNNER"], json.dumps([code, row["entry_point"], [row["inputs"][i]]])], **g["LARGE_LIMITS"]).stdout or "{}").splitlines()[0] or "{}"); return r.get("ok")
if __name__ == "__main__" and ARG4[0] == "make":
    CH9 = choices(); PC, rows, n = {}, [], Counter()
    for wt, L in groups(scores(ARG4[1])).items():
        w, t = wt.split("|"); row = row_of(w, t)
        for x, y in itertools.combinations(L, 2):
            cx, cy = T9[x]["code"]["other"], T9[y]["code"]["other"]; d = [i for i, (a, b) in enumerate(zip(P9[x]["other"], P9[y]["other"])) if json.dumps(a, sort_keys=True) != json.dumps(b, sort_keys=True)]; X, Y = ({str(i): typed(row, c, i) for i in d} for c in (cx, cy)); d = [str(i) for i in d if X[str(i)] and Y[str(i)] and X[str(i)] != Y[str(i)]]
            if not d: n["no typed difference"] += 1; continue
            k = f"{wt}|{x.split('|')[2]}~{y.split('|')[2]}"; T9[k] = {"v87": {i: X[i] for i in d}, "other": {i: Y[i] for i in d}, "code": {"v87": cx, "other": cy}}; PC[k] = [x, y]; n[w] += 1
            for f, Q2 in (("", question2), ("p", question2p)): rows += [{"id": f"{k}|{o}{f}", "n": 1, "messages": [{"role": "user", "content": Q2(row, k, o, [] if f else CH9[w, t])}]} for o in ("vo", "ov")]
    json.dump(PC, open(HC / "ch_pairs.json", "w")); (HC / "ch_in.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows)); print(dict(n), "|", len(rows), "answers per model"); print(rows[0]["messages"][0]["content"][:1500] if rows else "")
if __name__ == "__main__" and ARG4[0] == "eval":
    S, PC, T = scores(ARG4[1]), json.load(open(HC / "ch_pairs.json")), {}
    for r in map(json.loads, open(ARG4[2])):
        k, o = r["id"].rsplit("|", 1)
        for q in r["p"]:
            a, b = q.get("A", 0), q.get("B", 0)
            if a + b: T.setdefault(k, []).append((b - a) / (a + b) * (1 if o.startswith("vo") else -1))  # > 0: the second one is better
    W4 = defaultdict(list)
    for k, v in T.items(): s = sum(v) / len(v); x, y = PC[k]; W4[x].append(-s); W4[y].append(s)
    out = dict(S); moved = []
    for wt, L in groups(S).items():
        top = max(S[k] for k in L); L = [k for k in L if k in W4]
        if len(L) < 2: continue
        best = max(L, key=lambda k: (sum(W4[k]) / len(W4[k]) + S[k]) / 2)  # mean of: against the other challengers, against V87's result
        if S[best] < top: out[best], moved = top, moved + [f"{wt.split('/')[1]}:{best.split('|')[2]}"]; [out.__setitem__(k, min(out[k], top - 0.01)) for k in L if k != best]
    for part in ("test", "lab"): (HC / f"chal_{part}.jsonl").write_text("".join(json.dumps({"id": f"{k}|vo", "p": [{"a": (1 + s) / 2, "b": (1 - s) / 2, "both": 0, "neither": 0}]}) + "\n" for k, s in out.items() if (k.split("|")[0] == "test") == (part == "test")))
    print(len(T), "pairs of challengers; another challenger put on top in:", " ".join(moved) or "-")
