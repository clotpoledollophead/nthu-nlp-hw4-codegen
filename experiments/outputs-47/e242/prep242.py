"""E242 (12-23): "plain completions propose, reasoning models may veto". For every task the answer of V87 meets its challengers: the favourite of the 7B's plain completions (missing imports added), the
favourite of the 7B's normal programs and the pick of V88's learned vote, if they differ from V87's answer. A reasoning model sees the description and up to two calls on which both results differ (the
shortest ones) and names the result that contradicts the description, if any. The same text for every task; every pair is asked in both orders. No label is used here.
Usage: prep242.py lab|test OUT.jsonl SAMPLES_PER_ORDER THINKING_TOKENS [MIN_SHARE [MODEL,MODEL,... EARLIER.pairs.json]]. The pairs are saved as OUT.pairs.json. With models (q3, q35, ...) the favourites
of their plain completions are the challengers, and pairs that an earlier file already has are left out. Written with Claude."""
import os, sys; ARG = sys.argv[1:]; sys.argv = sys.argv[:1]; H_ = os.path.dirname(os.path.abspath(__file__)); ARG[1] = os.path.join(H_, ARG[1]); os.chdir(os.path.join(H_, "../e241")); sys.path[:0] = [os.getcwd(), "../e214", "../v87nb"]
from form241 import *
import agree241 as A2
from pathlib import Path as _P
ASK = """{task}

Two programs were written for this description. They return different results, for example:

{calls}

Compare both results with the description, phrase by phrase. A result contradicts the description if it breaks something that the description says (what is computed or counted, which items, which order, which format, a special case), or if it is wrong when you work out the call.
A result does not contradict the description if it only settles something that the description leaves open, such as upper or lower case, None or -1, a list or one joined string, one more level of brackets, or the order of items when no order is given. Then it is acceptable, even if you would have chosen something else.
Tuples and sets are shown as lists. Settle each point once.

End with one line: "Contradicts: A", "Contradicts: B", "Contradicts: both" or "Contradicts: neither"."""
cutx = lambda s, n=300: s if len(s) <= n else s[:n * 2 // 3] + " ... " + s[-n // 3:]
def question(row, a, b):
    """a, b: outputs shown as result A and result B."""
    d = [i for i, (x, y) in enumerate(zip(a, b)) if V.K([x]) != V.K([y])]; call = lambda i: row["entry_point"] + re.sub(r",\s*\)$", ")", row["inputs"][i].strip()); js = lambda v: cutx(repr(v))
    d = sorted(sorted(d, key=lambda i: len(row["inputs"][i]) + len(js(a[i])) + len(js(b[i])))[:2]); return ASK.format(task=row["prompt"].split("\n\nIt will be called")[0].rstrip(), calls="\n".join(f"{cutx(call(i))}\n  Result A: {js(a[i])}\n  Result B: {js(b[i])}" for i in d))
def challengers(a, m, plain, v88, low, more=None):
    """{key: record}; a = V87's answer; more: {model: plain completions} replaces the first three sources."""
    C_ = {}
    for name, (o, p) in ((("plain", favourite(plain)), ("chat", favourite(m["c7"])), ("v88", (v88, 1.0))) if more is None else [("plain " + x, favourite(y)) for x, y in more.items()]):
        if o is None or V.K(o) == V.K(a) or len(o) != len(a) or p < low: continue
        k = V.K(o); r = C_.setdefault(k, {"outputs": o, "from": {}}); r["from"][name] = round(p, 3)
    for k, r in C_.items(): r["plain share"] = round(sum(V.K(o) == k for o in plain if o) / max(len(plain), 1), 3)
    return C_
if __name__ == "__main__":
    part, out, n, think, low = ARG[0], _P(ARG[1]), int(ARG[2]), int(ARG[3]), float(ARG[4]) if len(ARG) > 4 else 0.0; Z = {}
    if part == "lab":
        LT = average([LET[m]["many_MS"] for m in ("7b", "q3", "q35")]); A2.LT = LT; R = A2.table("vote"); pen = [1.0] * 5 + [0.05]; lab = {k: v for k, v in R.items() if k[0] != "known" and v[2] is not None}; W = {t: fit2([(v[1], v[2]) for k, v in lab.items() if k[1] != t], pen)[0] for t in {t for s, t in R if s != "known"}}
        for s in SETS:
            for t in E.M[s]:
                a = V.answer(E.M[s][t]); k = V.K(a) if (s, t) not in R else R[s, t][0][int(np.argmax(R[s, t][1] @ W[t]))]; v88 = a if k == V.K(a) else next(o for o in C.OPT[s][t]["options"] if V.K(o) == k); Z[s, t] = a, E.M[s][t], RAWS["7b"][s].get(t, []), v88
        rows = Q3.ROWS
    else:
        import compare_base87_lib as L
        old, new, P_ = L.read(O / "submission-v87.csv"), L.read(O / "submission-v88.csv"), json.load(open(HX / "outs_imp_test_7b.json")); Z = {("test", t): (old[t], V.TEST[t], P_[t], new[t]) for t in old}; rows = Q3.ROWS
    Q, pairs = [], {}; MODELS_ = ARG[5].split(",") if len(ARG) > 5 else []; seen = {(k.rsplit("|", 1)[0], V.K(p["other"])) for f in ARG[6:] for k, p in json.load(open(os.path.join(H_, f))).items()}; first = Counter(k.rsplit("|", 1)[0] for f in ARG[6:] for k in json.load(open(os.path.join(H_, f)))); TP = {x: json.load(open(HX / f"outs_imp_test_{x}.json")) for x in MODELS_} if part == "test" else {}
    for (s, t), (a, m, plain, v88) in Z.items():
        if a is None: continue
        more = {x: (TP[x][t] if part == "test" else RAWS[x][s].get(t, [])) for x in MODELS_} if MODELS_ else None
        for i, r in enumerate([r for k, r in challengers(a, m, plain, v88, low, more).items() if (f"{s}|{t}", k) not in seen], first[f"{s}|{t}"]):
            b = r.pop("outputs"); pairs[f"{s}|{t}|{i}"] = {**r, "v87": a, "other": b, "number": num(a), "differs": kind(a, b)}
            for order in ("vo", "ov"): Q.append({"id": f"{s}|{t}|{i}|{order}", "messages": [{"role": "user", "content": question(rows[s][t], *((a, b) if order == "vo" else (b, a)))}], "n": n, "think": think})
    out.write_text("".join(json.dumps(q) + "\n" for q in Q)); json.dump(pairs, open(str(out) + ".pairs.json", "w")); print(part, len(pairs), "pairs,", len(Q), "questions,", len(Q) * n, "samples per model | numbers", sum(p["number"] for p in pairs.values()), "| sources", Counter("+".join(p["from"]) for p in pairs.values()), "| per set", Counter(k.split("|")[0] for k in pairs), "| average characters", sum(len(q["messages"][0]["content"]) for q in Q) // len(Q))
    for q in Q[:1] + Q[len(Q) // 2:len(Q) // 2 + 1]: print("=====", q["id"]); print(q["messages"][0]["content"])
