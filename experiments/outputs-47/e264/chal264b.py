"""E264, second version: challengers compared with each other, results only (E260: showing the programs harms the judge), with the prompts of E268. Weakness of E254-E263: V87's answer is replaced by the challenger with the
highest score against V87's result, but in tasks with several challengers a wrong one often has the highest score although the right one is there too (391, 218). As in ExPairT-LLM (arXiv 2511.10855) the remaining results
meet each other: for every task in which at least two challengers have a score F of at least -0.25 against V87's result, the best three are compared in pairs: the rule cards are chosen from the difference between these two
(same question as E268), then the thinking mode names the better one, both orders, two answers each. The same text for every task.
Usage: chal264b.py pairs F_test,F_lab[,more] -> b_pairs.json, b_choose_in.jsonl;   chal264b.py ask F.. b_choose_q35.jsonl -> b_in.jsonl;   chal264b.py eval F.. b_q35.jsonl -> chal_test.jsonl, chal_lab.jsonl.
F files: later files only fill in pairs that the earlier ones do not have (f_test,f_lab,stack_test,stack_lab). Written with Claude."""
import os, sys; ARGC = [sys.argv[1]] + [",".join(os.path.abspath(p) for p in a.split(",")) for a in sys.argv[2:]]; sys.argv = [sys.argv[0], "none"]; HC = os.path.dirname(os.path.abspath(__file__)); H8C = os.path.join(HC, "../e268"); os.chdir(H8C); sys.path.insert(0, H8C)
import itertools
from collections import defaultdict
from choose268 import *
os.chdir(H8C); sys.argv = [sys.argv[0], "none"]; from think268 import *
MOST4, LOW4 = 3, -0.25
def score_files(files):
    S = {}
    for p in files.split(","):
        for k, s in scores(p).items(): S.setdefault(k, s)
    return S
def groups(S):
    G4 = defaultdict(list)
    for k, s in S.items():
        if s >= LOW4 and k in T9 and T9[k].get("code") and not (k.startswith("test") and LM9["test"][k.split("|")[1]] >= LM9["cut"]): G4["|".join(k.split("|")[:2])].append((s, k))
    return {t: [k for _, k in sorted(L, reverse=True)[:MOST4]] for t, L in G4.items() if len(L) > 1}
def typed(row, code, i): return json.loads((g["run_in_sandbox"](["-c", g["CALL_RUNNER"], json.dumps([code, row["entry_point"], [row["inputs"][i]]])], **g["LARGE_LIMITS"]).stdout or "{}").splitlines()[0] or "{}").get("ok")
def load():
    D = json.load(open(f"{HC}/b_pairs.json")); T9.update({k: d["typed"] for k, d in D.items()}); return D
if __name__ == "__main__" and ARGC[0] == "pairs":
    D, rows, n = {}, [], Counter()
    for wt, L in groups(score_files(ARGC[1])).items():
        w, t = wt.split("|"); row = row_of(w, t)
        for x, y in itertools.combinations(L, 2):
            cx, cy = T9[x]["code"]["other"], T9[y]["code"]["other"]; d = [i for i, (a, b) in enumerate(zip(P9[x]["other"], P9[y]["other"])) if json.dumps(a, sort_keys=True) != json.dumps(b, sort_keys=True)]; X, Y = ({str(i): typed(row, c, i) for i in d} for c in (cx, cy)); d = [str(i) for i in d if X[str(i)] and Y[str(i)] and X[str(i)] != Y[str(i)]]
            if not d: n["no typed difference"] += 1; continue
            k = f"{wt}|{x.split('|')[2]}~{y.split('|')[2]}"; D[k] = {"pair": [x, y], "typed": common9({"v87": {i: X[i] for i in d}, "other": {i: Y[i] for i in d}})}; T9[k] = D[k]["typed"]; n[w] += 1
            for o in ("vo", "ov"): rows.append({"id": f"{k}|{o}", "n": 2, "messages": [{"role": "user", "content": question6(row, k, o)[0]}]})
    json.dump(D, open(f"{HC}/b_pairs.json", "w")); open(f"{HC}/b_choose_in.jsonl", "w").write("".join(json.dumps(r) + "\n" for r in rows)); print(dict(n), "|", len(rows), "questions about the rules")
if __name__ == "__main__" and ARGC[0] == "ask":
    D, F6 = load(), {}
    for r in map(json.loads, open(ARGC[2])):
        k, o = r["id"].rsplit("|", 1); ids = list(range(len(C6))); ids = ids if o == "vo" else ids[::-1]; F6.setdefault(k, Counter())
        for x in r["texts"]:
            c = read6(x, len(C6))
            if c is not None: F6[k].update(ids[i] for i in c[:TWO6]); F6[k]["n"] += 1
    CH = {k: [i for i, n in sorted(((i, n) for i, n in f.items() if i != "n"), key=lambda z: -z[1]) if n * 2 >= f["n"]][:TWO6] for k, f in F6.items() if f["n"]}; json.dump(CH, open(f"{HC}/b_cards.json", "w")); rows = []
    for k in D:
        w, t, _ = k.split("|"); ids = CH.get(k, []); rows += [{"id": f"{k}|{o}", "n": 2, "messages": [{"role": "user", "content": head(row_of(w, t), k, o, ids) + "\n\n" + PICK8.replace("{rule}", " Where one of the rules above speaks about this point, follow it." if ids else "")}]} for o in ("vo", "ov")]
    open(f"{HC}/b_in.jsonl", "w").write("".join(json.dumps(r) + "\n" for r in rows)); print(len(D), "pairs of challengers,", sum(bool(v) for v in CH.values()), "with a rule,", sum(r["n"] for r in rows), "answers"); print(rows[0]["messages"][0]["content"] if rows else "")
if __name__ == "__main__" and ARGC[0] == "eval":
    S, D, T, W4 = score_files(ARGC[1]), load(), {}, defaultdict(list)
    for r in map(json.loads, open(ARGC[2])):
        k, o = r["id"].rsplit("|", 1)
        for q in r["p"]:
            a, b = q.get("A", 0), q.get("B", 0)
            if a + b: T.setdefault(k, []).append((b - a) / (a + b) * (1 if o == "vo" else -1))  # > 0: the second one is better
    for k, v in T.items(): s = sum(v) / len(v); x, y = D[k]["pair"]; W4[x].append(-s); W4[y].append(s)
    out, moved = dict(S), []
    for wt, L in groups(S).items():
        top, L = max(S[k] for k in L), [k for k in L if k in W4]
        if len(L) < 2: continue
        best = max(L, key=lambda k: (sum(W4[k]) / len(W4[k]) + S[k]) / 2)  # mean of: against the other challengers, against V87's result
        if S[best] < top:  # the top challenger speaks against V87's result, and this one beats the top challenger
            moved.append(f"{wt.split('/')[1]}:{best.split('|')[2]}"); out[best] = top
            for k in L: out[k] = out[k] if k == best else min(out[k], top - 0.01)
    for part in ("test", "lab"): open(f"{HC}/chal_{part}.jsonl", "w").write("".join(json.dumps({"id": f"{k}|vo", "p": [{"a": (1 + s) / 2, "b": (1 - s) / 2, "both": 0, "neither": 0}]}) + "\n" for k, s in out.items() if (k.split("|")[0] == "test") == (part == "test")))
    print(len(T), "pairs of challengers; another challenger put on top in:", " ".join(moved) or "-")
