"""E281: the comparison with chosen rules for the descriptions in the short wording, with the notebook's simple way of choosing the rivals instead of the learned vote's first three results (E265): every other result that at
least one reasoning program gives, or a tenth of Coder-7B's chat programs, or a tenth of one model's plain completions; at most six, by the sum of the shares. So tasks on which V87's programs agree are questioned too when a
model's plain completions disagree (E279). The same rule for the labelled train/dev tasks (both wordings), which only serve to count. Prompts of E268; stored answers to identical prompts are used again.
Usage: pairs281.py make [PLAIN MODELS] -> pairs281.json, typed281.json, choose_in.jsonl;   pairs281.py read choose_q35.jsonl -> cards281.json, j_in_test.jsonl, j_in_lab.jsonl, reuse.jsonl. Written with Claude."""
import json, os, sys; ARG1_ = [os.path.abspath(a) if a.endswith(".jsonl") else a for a in sys.argv[1:]]; HX1 = os.path.dirname(os.path.abspath(__file__)); O_1 = os.path.dirname(HX1); LOW1, MOST1 = 0.1, 6
if __name__ == "__main__" and ARG1_[0] == "make":
    MOD = (ARG1_[1] if len(ARG1_) > 1 else "7b,q3,q35").split(","); sys.argv = ["x", ",".join(MOD)]; sys.path.insert(0, f"{O_1}/e265"); from options265 import *
    old1 = L.read(O5 / "submission-v87.csv"); PLT = {m: test_plain(m) for m in MOD}; tasks = [(s, t, E.M[s][t], V.answer(E.M[s][t]), {m: RAWS[m][s].get(t, []) for m in MOD}) for s in SETS for t in E.M[s]] + [("test", t, V.TEST[t], old1[t], {m: PLT[m].get(t, []) for m in MOD}) for t in sorted(OWN) if old1[t]]
    R1, n = {}, Counter()
    for s, t, m, a, pl in tasks:
        sup, strong, obj, src = Counter(), set(), {}, {}
        for name, X in [("chat", m["c7"]), ("q3", m["q3"]), ("q3first", m["q3first"]), ("q35", m["q35"])] + [(f"plain {q}", pl[q]) for q in MOD]:
            c = Counter()
            for o in X:
                if o and not V.none(o) and len(o) == len(a or o): k = V.K(o); c[k] += 1; obj.setdefault(k, o)
            for k, x in c.items():
                share = x / max(len(X), 1); sup[k] += share; src.setdefault(k, {})[name] = round(share, 3)
                if name.startswith("q") or share >= LOW1: strong.add(k)
        if not a: n["V87 has no answer"] += 1; continue
        L_ = [k for k, _ in sup.most_common() if k in strong and k != V.K(a)][:MOST1]
        if L_: R1[s, t] = (a, src.get(V.K(a), {}), [(k, obj[k], src[k]) for k in L_])
    B1 = programs(set(R1)); rows1 = lambda s, t: V.VAL_ROWS[t] if s == "style" and hasattr(V, "VAL_ROWS") else E.ROW[t]; jobs, PR1 = [], {}
    for (s, t), (a, sa, L_) in R1.items():
        ca = B1[s, t].get(V.K(a))
        for i, (k, o, sk) in enumerate(L_):
            ck = B1[s, t].get(k); d = [j for j, (x, y) in enumerate(zip(a, o)) if V.K([x]) != V.K([y])]
            if ca is None or ck is None: n[f"{s}: no program"] += 1; continue
            key = f"{s}|{t}|r{i}"; PR1[key] = {"v87": a, "other": o, "from": sk, "from v87": sa, "code": {"v87": ca, "other": ck}}; jobs += [(key, side, j, (rows1(s, t), c, j)) for j in d for side, c in (("v87", ca), ("other", ck))]
    outs = list(g5["sandbox_pool"].map(typed, [j[3] for j in jobs])); TY1 = {k: {"v87": {}, "other": {}, "code": p["code"]} for k, p in PR1.items()}
    for (key, side, j, _), o in zip(jobs, outs): TY1[key][side][str(j)] = o
    for key in list(PR1):
        d = [j for j in TY1[key]["v87"] if TY1[key]["v87"][j] and TY1[key]["other"][j]]; TY1[key]["v87"], TY1[key]["other"] = {j: TY1[key]["v87"][j] for j in d}, {j: TY1[key]["other"][j] for j in d}
        if not d: n["no typed difference"] += 1; del PR1[key], TY1[key]
    json.dump(PR1, open(f"{HX1}/pairs281.json", "w")); json.dump(TY1, open(f"{HX1}/typed281.json", "w")); print(len(PR1), "pairs", dict(Counter(k.split("|")[0] for k in PR1)), "on", len({tuple(k.split("|")[:2]) for k in PR1}), "tasks |", dict(n), flush=True); os.execv(sys.executable, [sys.executable, os.path.abspath(__file__), "questions"])
if __name__ == "__main__" and ARG1_[0] in ("questions", "read"):
    sys.argv = ["x", "none"]; sys.path.insert(0, f"{O_1}/e268"); os.chdir(f"{O_1}/e268"); from choose268 import *
    from ask268 import head, LONG8
    sys.path.insert(0, f"{O_1}/e248"); from eval248 import V as V1
    PR1, TY1 = json.load(open(f"{HX1}/pairs281.json")), {k: common9(t) for k, t in json.load(open(f"{HX1}/typed281.json")).items()}; CH8 = json.load(open(f"{O_1}/e268/cards268.json")); same = {}
    for k, p in P9.items():
        if k in T9 and k in CH8: same["|".join(k.split("|")[:2]), V1.K(p["v87"]), V1.K(p["other"])] = k
    twin = {}
    for k, p in PR1.items():
        x = same.get(("|".join(k.split("|")[:2]), V1.K(p["v87"]), V1.K(p["other"])))
        if x and x not in CHANGED9 and all(T9[x][s] == TY1[k][s] for s in ("v87", "other")): twin[k] = x
    T9.update(TY1)
    if ARG1_[0] == "questions":
        rows = [{"id": f"{k}|{o}", "n": 2, "messages": [{"role": "user", "content": question6(row_of(*k.split("|")[:2]), k, o)[0]}]} for k in PR1 if k not in twin for o in ("vo", "ov")]
        open(f"{HX1}/choose_in.jsonl", "w").write("".join(json.dumps(r) + "\n" for r in rows)); print(len(twin), "pairs are known from E268;", len(rows), "questions about the rules")
    else:
        F1, bad = {}, 0
        for r in map(json.loads, open(ARG1_[1])):
            k, o = r["id"].rsplit("|", 1); ids = list(range(len(C6))); ids = ids if o == "vo" else ids[::-1]; F1.setdefault(k, Counter())
            for x in r["texts"]:
                c = read6(x, len(C6))
                if c is None: bad += 1; continue
                F1[k].update(ids[i] for i in c[:TWO6]); F1[k]["n"] += 1
        CH1 = {k: [i for i, n in sorted(((i, n) for i, n in f.items() if i != "n"), key=lambda z: -z[1]) if n * 2 >= f["n"]][:TWO6] for k, f in F1.items() if f["n"]}; CH1.update({k: CH8[x] for k, x in twin.items()}); json.dump(CH1, open(f"{HX1}/cards281.json", "w")); names = [n for n, *_ in C6]
        old = {r["id"]: r for r in map(json.loads, open(f"{O_1}/e268/j268_lab.jsonl"))}; text = {r["id"]: r["messages"][0]["content"] for r in map(json.loads, open(f"{O_1}/e268/j_in_lab.jsonl"))}; rows, again = [], []
        for k in PR1:
            w, t, _ = k.split("|"); ids = CH1.get(k, [])
            for o in ("vo", "ov"):
                q = head(row_of(w, t), k, o, ids) + "\n\n" + (LONG8 if ids else LONG8.replace(OPEN_RULES, OPEN)); x = f"{twin[k]}|{o}" if k in twin else None
                if x in old and text.get(x) == q: again.append({"id": f"{k}|{o}", "p": old[x]["p"], "texts": old[x]["texts"]})
                else: rows.append({"id": f"{k}|{o}", "messages": [{"role": "user", "content": q}]})
        for part in ("test", "lab"): open(f"{HX1}/j_in_{part}.jsonl", "w").write("".join(json.dumps(r) + "\n" for r in rows if (r["id"].split("|")[0] == "test") == (part == "test")))
        open(f"{HX1}/reuse.jsonl", "w").write("".join(json.dumps(r) + "\n" for r in again))
        print(len(CH1), "pairs, unreadable answers", bad, "| rules per pair", dict(sorted(Counter(len(v) for v in CH1.values()).items())), "|", len(again), "answers used again,", len(rows), "questions; most chosen:", ", ".join(f"{names[i]} {n}" for i, n in Counter(i for v in CH1.values() for i in v).most_common(12)))
