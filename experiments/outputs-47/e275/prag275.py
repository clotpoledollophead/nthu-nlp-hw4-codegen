"""E275: sentence against sentence. Weaknesses of the judges so far: shown the bare results they do not see what a program does (452, 906), shown the programs they criticise the method instead of the result (E260). Idea from
pragmatic reasoning (CodeRSA, arXiv 2502.15835: an author who wanted the other result would have described it differently): Qwen3.5-9B describes a typical program of each result in one exact sentence, in the style of the
collection (six similar train/dev examples "program, call with result, description" in front), and then compares the two new sentences with the given one: which of them says the same?
Results are not judged and programs are not shown in the comparison. The same text for every pair, both orders; the first answer uses the descriptions of the most typical programs, the second question those of the next ones.
Usage: prag275.py describe -> d_in.jsonl;   prag275.py ask d_q35.jsonl ODDS_test,ODDS_lab LOW -> p_in_test.jsonl, p_in_lab.jsonl (then judge258.py new IN OUT 2 700 HUB REV). Written with Claude."""
import os, sys; ARGP = [",".join(os.path.abspath(p) for p in a.split(",")) if ".jsonl" in a else a for a in sys.argv[1:]]; sys.argv = [sys.argv[0], "none"]; HG = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HG, "../e273")); from reverse273 import *
def signature(row): return row["prompt"].split("def ")[-1].split("\n")[0].strip().rstrip(":")
def results_of(row, code, most=2):
    """Calls with what this program returns, in true Python form (shortest calls first)."""
    out = []
    for i in sorted(range(len(row["inputs"])), key=lambda i: len(row["inputs"][i]))[:most]:
        try: v = json.loads((g["run_in_sandbox"](["-c", g["CALL_RUNNER"], json.dumps([code, row["entry_point"], [row["inputs"][i]]])], **g["LARGE_LIMITS"]).stdout or "{}").splitlines()[0] or "{}").get("ok")
        except Exception: v = None
        if v: out.append(f"{short9(row['entry_point'] + re.sub(r',\s*\)$', ')', row['inputs'][i].strip()), 160)} -> {short9(v, 160)}")
    return out
LEAD = "Functions of one collection, each with a call and its result, followed by the sentence that says exactly what the function returns (which value, which items, which order and form, what happens in special cases).\n\n"
def block(code, calls, d=None): return f"Program:\n```python\n{code}\n```\nCall: " + "; ".join(calls) + "\nDescription:" + (f" {d}\n\n" if d else "")
def shots(row, w, memo={}):
    ok = set(json.load(open(O / "e251/pairs251.json"))["proven"]); ids = []
    for e in g["similar_examples"](row, 200):
        t = e["task_id"]
        if t in ok and t != row["task_id"] and t not in ids and len(ROW[t]["code"]) < 900: ids.append(t)
        if len(ids) == 6: break
    for t in ids:
        if t not in memo: memo[t] = results_of(ROW[t], ROW[t]["code"], 1)
    return "".join(block(program(ROW[t]["code"]), memo[t], text_of(ROW[t] if w == "orig" else VAL[t])) for t in ids[::-1])
END_S = 'End with one line: "Correct: A", "Correct: B", "Correct: both" or "Correct: neither".'
ASK_S = """An author wrote a function {f} and described it in one sentence:

"{d}"

Two other functions were written from this sentence, and they return different results. Someone who saw only the functions described each of them in one sentence:

Description A: "{a}"
Description B: "{b}"

Which of the two describes the author's function? A description is correct if everything that the author's sentence says also holds for it: what is returned, which items, which order, which form, which special cases. Other words for the same thing do not matter. If the author had meant the other function, which words of the author's sentence would be strange or missing? Quote the words of the author's sentence that decide.

{end}"""
if __name__ == "__main__" and ARGP[0] == "describe":
    C = json.load(open(f"{HV}/codes273.json")); jobs = []
    for wt, R in C.items():
        w, t = wt.split("|")
        if w == "test" and LM9["test"][t] >= LM9["cut"]: continue
        jobs += [(w, t, k, j, c) for k, L in R.items() for j, (c, n) in enumerate(L[:2]) if len(c) < 3000]
    front = {(w, t): LEAD + shots(row_of(w, t), w) for w, t in {j[:2] for j in jobs}}; calls = g["sandbox_pool"].map(lambda j: results_of(row_of(j[0], j[1]), j[4], 2), jobs)
    rows = [{"id": f"{w}|{t}|{k}|{j}", "prefix": front[w, t] + block(c, r)} for (w, t, k, j, c), r in zip(jobs, calls)]; open(f"{HG}/d_in.jsonl", "w").write("".join(json.dumps(r) + "\n" for r in rows)); print(len(rows), "programs to describe; average characters", sum(len(r["prefix"]) for r in rows) // len(rows)); print(next(r for r in rows if "MBPP/906" in r["id"])["prefix"][-1500:])
if __name__ == "__main__" and ARGP[0] == "ask":
    from eval248 import V
    D, S, low, n = defaultdict(dict), {}, float(ARGP[3]), Counter()
    for r in map(json.loads, open(ARGP[1])): w, t, k = r["id"].split("|", 2); k, j = k.rsplit("|", 1); D[w, t, k][int(j)] = r["text"].strip().strip('"')
    for p in ARGP[2].split(","):
        for r in map(json.loads, open(p)): k, o = r["id"].rsplit("|", 1); S.setdefault(k, []).extend((q["a"] - q["b"]) * (1 if o == "vo" else -1) for q in r["p"])
    out = {"test": [], "lab": []}
    for k, v in S.items():
        w, t, _ = k.split("|")
        if sum(v) / len(v) < low or k not in P9 or (w == "test" and LM9["test"][t] >= LM9["cut"]): continue
        row = row_of(w, t); a, b = D.get((w, t, V.K(P9[k]["v87"]))), D.get((w, t, V.K(P9[k]["other"])))
        if not a or not b: n["no description"] += 1; continue
        n[w] += 1
        for j in (0, 1):
            x, y = a.get(j, a[min(a)]), b.get(j, b[min(b)])
            for o in ("vo", "ov"): out["test" if w == "test" else "lab"].append({"id": f"{k}|{j}|{o}", "messages": [{"role": "user", "content": ASK_S.format(f=signature(row), d=text_of(row), a=x if o == "vo" else y, b=y if o == "vo" else x, end=END_S)}]})
    for part, L in out.items(): open(f"{HG}/p_in_{part}.jsonl", "w").write("".join(json.dumps(r) + "\n" for r in L))
    print(dict(n), "|", sum(map(len, out.values())), "questions"); print(out["test"][0]["messages"][0]["content"])
if __name__ == "__main__" and ARGP[0] == "merge":  # merge OUT_PREFIX: p_test.jsonl / p_lab.jsonl (ids pair|j|order) -> one line per pair and order
    for part in ("test", "lab"):
        M = {}
        for r in map(json.loads, open(f"{HG}/p_{part}.jsonl")): k, j, o = r["id"].rsplit("|", 2); M.setdefault(f"{k}|{o}", []).extend(r["p"])
        open(f"{ARGP[1]}_{part}.jsonl", "w").write("".join(json.dumps({"id": k, "p": p}) + "\n" for k, p in M.items())); print(part, len(M))
