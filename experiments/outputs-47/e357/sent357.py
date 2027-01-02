"""E357: sentence against sentence, for the precise descriptions (the plan of E275, never run, now with version 92's comparisons and better style examples). A precise description was written by somebody who had the finished function in front of them. So Qwen3.5-9B first writes
such a sentence for the typical programs of both results of a comparison (12 most similar precise descriptions of the test with the program behind version 92's answer in front, as in E347b; a task is never its own example), and then says which of the two new sentences
means the same as the given one. The judge sees neither programs nor results, so it cannot make the mistakes of the comparison (wrong hand calculation, the result judged by habit). Ideas: pragmatic reasoning (CodeRSA 2502.15835: somebody who had the other function in
front of them would have written another sentence), equivalence of code and documentation (2606.22247). One text for every comparison, no reference answers.
Stages: describe -> d_in.jsonl; ask -> q0_in.jsonl, q1_in.jsonl (typical program 1 and 2 of each result); score BASE_TAG NAME [KINDS ...] -> field "sentence" (signal SS in score89.py) in copies comp_MODE{NAME}.json, separations and changes. Written with Claude."""
import json, os, sys
from collections import Counter, defaultdict
H = os.path.dirname(os.path.abspath(__file__)); O = f"{H}/.."; CA = f"{O}/v89nb/cache"; STAGE, *REST = sys.argv[1:]; J = lambda p: [json.loads(l) for l in open(p)] if os.path.exists(p) else []
def put(p, rows): open(f"{H}/{p}", "w").write("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)); print(p, len(rows), "prompts")
ORDERS = ("old first", "new first")
ASK = """The editor of a collection of Python functions looked at every finished function and wrote one sentence that says exactly what it returns. For one function the sentence is:

"{given}"

Two other functions return different results. Each of them was described in the same way, by somebody who saw only this function:

Sentence A: "{a}"
Sentence B: "{b}"

One of these two functions does the same as the editor's function. Which one? Go through the editor's sentence phrase by phrase: what is returned, what is counted or computed, which items, which order, which form, which special cases, which argument plays which part. For each phrase on which A and B differ, quote the words and say whether A and B agree with it, contradict it or leave it out. Other words for the same thing do not matter, and a detail that only A or only B mentions counts against it only if the editor's sentence excludes it. An editor who had the other function in front of them would have written another sentence: which words of the editor's sentence would then be strange or missing?

End with one line: "Correct: A", "Correct: B", "Correct: both" or "Correct: neither"."""
def exact(m): return {k: c for k, c in json.load(open(f"{CA}/comp_{m}_n92.json")).items() if not c["own"]}
if STAGE == "describe":
    rows, seen = [], {}
    for r in J(f"{O}/e347/in347b.jsonl"):
        v, m, key = r["id"].split("|", 2)
        if v == "b" and int(key.rsplit("|", 1)[1]) < 2: rows.append({"id": f"{m}|{key}", "prefix": r["prefix"]})
    put("d_in.jsonl", rows); print(Counter(r["id"].split("|")[0] for r in rows)); print(rows[len(rows) // 3]["prefix"][-900:])
if STAGE == "ask":
    D = defaultdict(dict); same = none = 0; Q = [[], []]
    for r in J(f"{H}/d_out.jsonl"):
        name, j = r["id"].rsplit("|", 1); text = r["text"].strip().strip('"').strip()
        if len(text.split()) >= 5: D[name][int(j)] = text
    given = {(m, r["key"].split("|")[0]): r["target"].strip() for m in ("test", "style") for r in J(f"{CA}/dump_reverse_{m}_r47.jsonl")}
    for m in ("test", "style"):
        for k in exact(m):
            t = k.split("|")[0]; a, b = D.get(f"{m}|{t}|answer"), D.get(f"{m}|{k}"); asked = set()
            if not a or not b: none += 1; continue
            for j in (0, 1):
                x, y = a.get(j, a[min(a)]), b.get(j, b[min(b)])
                if x == y: same += 1; continue
                if (x, y) in asked: continue
                asked.add((x, y)); Q[j] += [{"id": f"{m}|{k}|{j}|{o}", "messages": [{"role": "user", "content": ASK.format(given=given[m, t], a=x if o == ORDERS[0] else y, b=y if o == ORDERS[0] else x)}]} for o in ORDERS]
    put("q0_in.jsonl", Q[0]); put("q1_in.jsonl", Q[1]); print("without a sentence:", none, "| the same sentence for both results:", same); print(Q[0][len(Q[0]) // 2]["messages"][0]["content"][:1500])
if STAGE == "score":
    BASE, NAME, *KINDS = REST; P = defaultdict(list)
    for f in ("q0_out.jsonl", "q1_out.jsonl"):
        for r in J(f"{H}/{f}"):
            name, j, o = r["id"].rsplit("|", 2); P[name].append(sum(p["b"] - p["a"] for p in r["p"]) / len(r["p"]) * (1 if o == ORDERS[0] else -1))
    W = {}
    for m in ("test", "style"):
        for k, c in exact(m).items(): W[m, k.split("|")[0], c["new"], c["old"]] = sum(v) / len(v) if (v := P.get(f"{m}|{k}")) else 0.0
    for m in ("test", "style", "orig"):
        f = f"{CA}/comp_{m}{BASE}.json"
        if not os.path.exists(f): continue
        C = json.load(open(f)); n = 0
        for k, c in C.items():
            v = W.get((m, k.split("|")[0], c["new"], c["old"]))
            if v is not None: c["sentence"] = v; n += 1
        q = f"{CA}/comp_{m}{NAME}.json"; json.dump(C, open(q + ".new", "w")); os.replace(q + ".new", q); d = f"{CA}/duels_{m}{BASE}.json"; open(f"{CA}/duels_{m}{NAME}.json", "w").write(open(d).read() if os.path.exists(d) else "{}"); print(m, NAME, f"signal for {n} of {sum(not c['own'] for c in C.values())} comparisons of precise descriptions")
    os.environ["TAG"] = NAME; sys.argv = ["x"]; sys.path.insert(0, f"{O}/v89nb"); import score89 as S
    def style(k):
        a, b = [], []
        for key, c in S.C["style"].items():
            r = S.V.K(S.L["style"][key.split("|")[0]]["ref"]); x, o = S.V.K(json.loads(c["new"])) == r, S.V.K(json.loads(c["old"])) == r; s = S.signal(c, k)
            if x != o and s is not None: (a if x else b).append(s)
        return sum((x > y) + (x == y) / 2 for x in a for y in b) / (len(a) * len(b)), len(a), len(b)
    for k in ("J", "R", "SS"): r, y = S.separation(k), style(k); print(f"separation {k:3} reading list {r[0]:.3f} ({r[1]}/{r[2]}), style {y[0]:.3f} ({y[1]}/{y[2]}), mean {(r[0] + y[0]) / 2:.3f}")
