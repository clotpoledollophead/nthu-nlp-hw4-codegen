"""E308: a larger practice set for the short descriptions. Only 128 labelled short tasks exist, 10-16 of them with a right rival, too few to tell close variants of the comparison apart. Qwen3.5-9B (one of the three models) turns each of the 344
exact test descriptions back into one short sentence as in the collection's own wording; eight labelled tasks that exist in both wordings show how. The practice label is version 89's own answer for the exact description (no answer key, no
hand-written text). The set is used to compare methods for short descriptions and to calibrate the kinds of evidence, never as an answer. The same text for every task.
Usage: make308.py ask -> in308.jsonl;   make308.py read OUT -> short308.json {task: sentence}. Written with Claude."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(HERE); W = sys.argv[1]
S = json.load(open(f"{O}/v89nb/cache/lab89.json")); own = json.load(open(f"{O}/v89nb/own89.json")); T = {r["task_id"]: r for r in map(json.loads, open(f"{O}/../data/test.jsonl", encoding="utf-8-sig"))}
line = lambda x: " ".join(re.sub(r"https?://\S+", "", x.split("\n\nImplement")[0]).split()); words = lambda x: set(re.findall(r"[a-z]+", x.lower())); head = lambda x: x.split("Implement this Python function:")[-1].strip()
ASK = """In a collection of small Python exercises every task was first written as one short sentence. Later some sentences were rewritten so that they say exactly what the author's function returns.
You get an exact sentence and the header of the function. Give back the short sentence as it was first written: everyday words, only what the task is about. Leave out the details that only the exact sentence adds, such as the order of the items, special cases, rounding, or the form of the result, unless the short sentences below also name such things.
Answer with the short sentence alone."""
if W == "ask":
    P = [(t, line(S["style"][t]["prompt"]), line(S["orig"][t]["prompt"]), head(S["orig"][t]["prompt"])) for t in S["orig"]]; P = [p for p in P if len(p[2]) < 260 and p[1] != p[2]]; rows = []
    for t in sorted((t for t in T if not own[t]), key=lambda t: int(t[5:])):
        x = line(T[t]["prompt"]); near = sorted(P, key=lambda p: (-len(words(x) & words(p[1])) / max(1, len(words(x) | words(p[1]))), p[0]))[:8][::-1]
        shots = [m for _, a, b, h in near for m in ({"role": "user", "content": f"Exact sentence: {a}\nFunction: {h}"}, {"role": "assistant", "content": b})]
        rows.append({"id": t, "messages": [{"role": "system", "content": ASK}, *shots, {"role": "user", "content": f"Exact sentence: {x}\nFunction: {head(T[t]['prompt'])}"}]})
    open(f"{HERE}/in308.jsonl", "w").write("".join(json.dumps(r) + "\n" for r in rows)); print(len(rows), "sentences"); print(rows[40]["messages"][-3:])
else:
    A = {r["id"]: r["texts"] for r in map(json.loads, open(sys.argv[2]))}; out, n = {}, {"as asked": 0, "no usable sentence": 0, "same as the exact one": 0}
    for t, texts in A.items():
        x = line(T[t]["prompt"]); c = [y for y in (" ".join(z.strip().strip('"').split()) for z in texts) if re.match(r"(?i)write a (python )?function", y) and len(y) < 300 and "\n" not in y]
        if not c: n["no usable sentence"] += 1; continue
        if c[0] == x: n["same as the exact one"] += 1
        else: n["as asked"] += 1
        out[t] = c[0]
    json.dump(out, open(f"{HERE}/short308.json", "w"), indent=0); print(n, "| words: exact", round(sum(len(line(T[t]["prompt"]).split()) for t in out) / len(out), 1), "short", round(sum(len(v.split()) for v in out.values()) / len(out), 1)); import random
    for t in random.Random(8).sample(sorted(out), 25): print(t, "\n   exact:", line(T[t]["prompt"]), "\n   short:", out[t])
