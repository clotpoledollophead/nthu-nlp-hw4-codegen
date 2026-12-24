"""E350 (second version): a practice set for the exact descriptions. Only 5 or 6 labelled exact tasks have a right rival, and the reading list is my own reading, so two versions of the judge can hardly be told apart. Here the right results are known by construction:
for a task whose short sentence was understood in several ways, a program with one of these results is declared the author's program, and Qwen3-8B (one of the three models, but not the judge; thinking mode) writes the exact sentence for it, as the organisers did; six real
test tasks (short sentence, program, exact description) show how. Second version: only results that programs of at least two models gave (the first version often picked plain mistakes of one model), and the writer thinks first. The same text for every task; nothing is
written by hand. The set only compares methods: no answer of the test is taken from it.
Usage: make350.py ask -> in350.jsonl, targets350.json;   make350.py read OUT -> exact350.json {task: sentence}, refs350.json {task: results of the program}. Written with Claude."""
import json, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from same350 import same
O = os.path.dirname(HERE); W = sys.argv[1]; Z = json.load(open(f"{HERE}/pool350.json")); T = {r["task_id"]: r for r in map(json.loads, open(f"{O}/../data/test.jsonl", encoding="utf-8-sig"))}
KN = {"MBPP/" + t for t in "106 143 651 709 951 490 906 374 26 104 534 391 857 411 387 243 652 218 899 838 907 128 241 452 851 22".split()}  # tasks whose answer is uncertain are never examples
words = lambda x: set(re.findall(r"[a-z]+", x.lower())); size = lambda r: sum(r[1].values())
whole = lambda v: int(v) if isinstance(v, float) and abs(v) < 1e15 and v == int(v) else [whole(x) for x in v] if isinstance(v, list) else {k: whole(x) for k, x in v.items()} if isinstance(v, dict) else v
ASK = """In a collection of small Python exercises every task was first written as one short sentence, together with the author's program. Later the short sentences that left open what the program does were rewritten, so that a reader who does not know the program gets the same results.
You get the short sentence, the author's program, some calls with their results and, where other readers understood the short sentence differently, the results of their programs. Write the new sentence.
First go through the calls: what would a reader of the short sentence expect, and what does the author's program return? Where they differ, find the line of the program that makes the difference. The author's program is always right, even if it does not fit the short sentence: then the new sentence must describe what the program really does.
The new sentence starts like the short sentence, keeps its words where they are right, and says in a few more words what this function returns, above all what the other readers missed: the form of the result, the order, special cases, a different meaning of a word, or the fixed texts that it returns. A reader who has only your sentence must get exactly the program's results.
Speak in general terms: do not mention the calls or their values, do not explain step by step how the program works, and do not mention other readers. At most 40 words. Answer with the new sentence alone."""
def calls(t, out, other):
    """Up to four calls with the program's results, first those on which the other programs returned something else."""
    r = T[t]; name = r["entry_point"]; I = r["inputs"]; diff = lambda i: other is not None and i < len(other) and not same(out[i], other[i]); idx = ([i for i in range(len(out)) if diff(i)] + [i for i in range(len(out)) if not diff(i)])[:4]
    cut = lambda x, n=260: x if len(x) <= n else x[:n] + " ..."; args = lambda x: x.strip()[1:-1].strip().rstrip(",") if x.strip().startswith("(") and x.strip().endswith(")") else x
    return "\n".join(f"{name}({cut(args(str(I[i])))}) returns {cut(json.dumps(whole(out[i])))}" + (f" (other programs: {cut(json.dumps(whole(other[i])))})" if diff(i) else "") for i in sorted(idx))
def user(t, short, program, out, other): return f"Short sentence: {short}\n\nThe author's program:\n```python\n{program.strip()}\n```\n\nCalls:\n{calls(t, out, other)}"
if W == "ask":
    rng = random.Random(350); picks = {}
    for t in sorted(Z, key=lambda t: int(t[5:])):
        z = Z[t]; R = [r for r in z["results"] if len(r[1]) >= 2 and size(r) >= 3 and len(r[2]) < 1500]; other = [r for r in R if not same(r[0], z["final"])]; usual = [r for r in R if same(r[0], z["final"])]
        if not other: continue
        # exact test tasks: always a behaviour that the real description does not have; short test tasks: one time in three the usual behaviour
        pick = rng.choices(other, [size(r) ** .5 for r in other])[0] if not z["own"] or not usual or rng.random() < 2 / 3 else usual[0]
        rest = [r for r in z["results"] if not same(r[0], pick[0])]; picks[t] = {"out": pick[0], "program": pick[2], "count": pick[1], "other": max(rest, key=size)[0] if rest else None, "kind": "usual" if usual and pick is usual[0] else "other"}
    shots = [t for t, z in Z.items() if not z["own"] and z["final_program"] and t not in KN and len(z["final_program"]) < 900]; rows = []
    for t, p in picks.items():
        near = sorted((s for s in shots if s != t), key=lambda s: (-len(words(Z[s]["short"]) & words(Z[t]["short"])) / max(1, len(words(Z[s]["short"]) | words(Z[t]["short"]))), s))[:6][::-1]; m = [{"role": "system", "content": ASK}]
        for s in near:
            z = Z[s]; o = [r for r in z["results"] if not same(r[0], z["final"]) and size(r) >= 3]; m += [{"role": "user", "content": user(s, z["short"], z["final_program"], z["final"], o[0][0] if o else None)}, {"role": "assistant", "content": z["exact"]}]
        rows.append({"id": t, "n": 1, "messages": m + [{"role": "user", "content": user(t, Z[t]["short"], p["program"], p["out"], p["other"])}]})
    open(f"{HERE}/in350.jsonl", "w").write("".join(json.dumps(r) + "\n" for r in rows)); json.dump(picks, open(f"{HERE}/targets350.json", "w")); print(len(rows), "tasks;", {k: sum(p["kind"] == k for p in picks.values()) for k in ("usual", "other")}, "| from exact tasks", sum(not Z[t]["own"] for t in picks), "| example tasks", len(shots))
    print("longest prompt:", max(sum(len(m["content"]) for m in r["messages"]) for r in rows), "characters"); [print(m["role"], ":", m["content"], "\n") for m in rows[30]["messages"][-3:]]
else:
    A = {r["id"]: r["texts"] for r in map(json.loads, open(sys.argv[2]))}; P = json.load(open(f"{HERE}/targets350.json")); out, n = {}, {"written": 0, "unusable": 0, "same as the short one": 0}
    for t, texts in A.items():
        lines = [" ".join(re.sub(r"^(New sentence:|\*\*New sentence:\*\*)\s*", "", l.strip()).strip().strip('"').split()) for x in texts for l in x.strip().splitlines()[::-1]]
        c = [y for y in lines if re.match(r"(?i)write a (python )?function", y) and len(y.split()) <= 50 and "```" not in y and not re.search(r"(?i)other (readers|programs)", y)]
        if not c: n["unusable"] += 1; continue
        if c[0] == Z[t]["short"]: n["same as the short one"] += 1; continue
        n["written"] += 1; out[t] = c[0]
    json.dump(out, open(f"{HERE}/exact350.json", "w"), indent=0); json.dump({t: P[t]["out"] for t in out}, open(f"{HERE}/refs350.json", "w")); ln = lambda X: round(sum(len(x.split()) for x in X) / len(X), 1); real = [z["exact"] for z in Z.values() if z["exact"]]
    print(n, "| words: short", ln([Z[t]["short"] for t in out]), "new", ln(out.values()), "real exact ones", ln(real), "|", {k: sum(P[t]["kind"] == k for t in out) for k in ("usual", "other")})
