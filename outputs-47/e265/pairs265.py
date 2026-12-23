"""E265, step 2: comparison pairs for the disputed tasks in the short wording (and the labelled ones, both wordings): the learned vote's first three results against each other (a result needs a vote probability of at least
0.02; options265.json). The rule cards are chosen from the difference between the two results, with the same question as E268.
Usage: pairs265.py make -> pairs265.json, typed265.json, choose_in.jsonl;   pairs265.py read OUT.jsonl -> cards265.json. In a pair "v87" is the result that the vote ranks higher. Written with Claude."""
import os, sys; ARG5_ = [os.path.abspath(a) if a.endswith(".jsonl") else a for a in sys.argv[1:]]; sys.argv = [sys.argv[0], "none"]; HR = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HR, "../e268")); os.chdir(os.path.join(HR, "../e268"))
from choose268 import *
import itertools
FIRST5, LEAST5 = 3, 0.02
if ARG5_[0] == "make":
    D5_ = json.load(open(f"{HR}/options265.json")); PR5, TY5, rows, n = {}, {}, [], Counter()
    for key, L in D5_.items():
        w, t = key.split("|"); L = [(i, r) for i, r in enumerate(L[:FIRST5]) if (i == 0 or r["p"] >= LEAST5) and r.get("typed")]
        for (i, a), (j, b) in itertools.combinations(L, 2):
            d = [str(x) for x, (u, v) in enumerate(zip(a["o"], b["o"])) if V.K([u]) != V.K([v]) and a["typed"][x] and b["typed"][x]]
            if not d: n["no typed difference"] += 1; continue
            k = f"{key}|a{i}~a{j}"; PR5[k] = {"v87": a["o"], "other": b["o"], "p": [a["p"], b["p"]]}; TY5[k] = {"v87": {x: a["typed"][int(x)] for x in d}, "other": {x: b["typed"][int(x)] for x in d}, "code": {"v87": a["code"], "other": b["code"]}}; n[w] += 1
    json.dump(PR5, open(f"{HR}/pairs265.json", "w")); json.dump(TY5, open(f"{HR}/typed265.json", "w")); T9.update(TY5)
    for k in PR5:
        w, t, _ = k.split("|")
        for o in ("vo", "ov"): rows.append({"id": f"{k}|{o}", "n": 2, "messages": [{"role": "user", "content": question6(row_of(w, t), k, o)[0]}]})
    open(f"{HR}/choose_in.jsonl", "w").write("".join(json.dumps(r) + "\n" for r in rows)); print(dict(n), "pairs |", len(rows), "questions")
if ARG5_[0] == "read":
    KNOWN5 = {"26": {"letter for an argument"}, "104": {"one result per item"}, "106": {"add a collection"}, "387": {"named answers"}, "534": {"match and position"}, "951": {"position by position", "plural"}}; names = [n for n, *_ in C6]; F5, bad = {}, 0
    for r in map(json.loads, open(ARG5_[1])):
        k, o = r["id"].rsplit("|", 1); ids = list(range(len(C6))); ids = ids if o == "vo" else ids[::-1]; F5.setdefault(k, Counter())
        for x in r["texts"]:
            c = read6(x, len(C6))
            if c is None: bad += 1; continue
            F5[k].update(ids[i] for i in c[:TWO6]); F5[k]["n"] += 1
    CH5 = {k: [i for i, n in sorted(((i, n) for i, n in f.items() if i != "n"), key=lambda z: -z[1]) if n * 2 >= f["n"]][:TWO6] for k, f in F5.items() if f["n"]}; json.dump(CH5, open(f"{HR}/cards265.json", "w")); print(len(CH5), "pairs, unreadable answers", bad, "| cards per pair", dict(sorted(Counter(len(v) for v in CH5.values()).items())))
    for k, c in CH5.items():
        w, t, _ = k.split("|"); want = KNOWN5.get(t[5:]) if w == "test" else FIT2.get(t[5:]) and {FIT2[t[5:]]}
        if want: print(f"   {w} {t[5:]} {k.split('|')[2]}: {', '.join(names[i] + ' ' + str(F5[k][i]) for i in c) or 'none'}{'' if {names[i] for i in c} & want else '   <- wanted ' + '/'.join(sorted(want))}")
