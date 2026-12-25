"""E418: would the organisers have kept or rewritten the description if a given result were the right one? Builds the prompts for every candidate result of the short
test descriptions, the practice sentences and the labelled original sentences. Examples: test tasks only (kept sentences on which all programs agree; pairs of a
model-shortened sentence and the organisers' precise one), with our own answers, never reference answers. The labelled references are used only for scoring.
Generative AI usage: written with help from Claude."""
import csv, json, os, re
csv.field_size_limit(10**9)
H18 = os.path.dirname(os.path.abspath(__file__)); O18 = os.path.dirname(H18)
TEST = {r["task_id"]: r for r in map(json.loads, open(f"{O18}/../data/test.jsonl"))}
LABELLED = {r["task_id"]: r for f in ("train", "dev") for r in map(json.loads, open(f"{O18}/../data/{f}.jsonl"))}
OWN = json.load(open(f"{O18}/v89nb/own89.json")); LAB = json.load(open(f"{O18}/v89nb/cache/lab89.json"))
SUB = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(f"{O18}/submission-v101.csv"))}
SHORTENED = set(json.load(open(f"{O18}/e308/kept308_form.json"))) - {f"MBPP/{x}" for x in "143 159 452 857 838".split()}
load = lambda m, tag: json.load(open(f"{O18}/v89nb/cache/comp_{m}{tag}.json"))
val = lambda v: json.loads(v) if isinstance(v, str) else v
norm = lambda v: json.dumps(json.loads(json.dumps(v), parse_int=float), sort_keys=True)
words = lambda text: set(re.findall(r"[a-z]+", text.lower()))
sentence = lambda prompt: re.sub(r"\s*https?://\S+", "", prompt.split("\n\nImplement this Python function:")[0]).strip()
header = lambda prompt: next(l for l in prompt.split("\n") if l.startswith("def "))
short = lambda text, n=220: text if len(text) <= n else text[:n - 4] + " ..."
def whole(x):  # 5.0 and 5 are the same number for the metric: one spelling for every candidate
    if isinstance(x, float) and x.is_integer() and abs(x) < 1e15: return int(x)
    if isinstance(x, list): return [whole(y) for y in x]
    if isinstance(x, dict): return {k: whole(v) for k, v in x.items()}
    return x
def calls(m, t):
    if t in TEST: return [short(f"{TEST[t]['entry_point']}({i[1:-2] if i.endswith(',)') else i[1:-1]})") for i in TEST[t]["inputs"]]
    r = LABELLED[t]; out = []
    for a in r["test_list"]:
        a = a.strip(); a = a[7:] if a.startswith("assert ") else a; i = a.index(r["entry_point"]); depth = 0; j = i + len(r["entry_point"])
        for k in range(j, len(a)):
            depth += a[k] in "([{"; depth -= a[k] in ")]}"
            if depth == 0 and a[k] == ")": break
        out.append(short(a[i:k + 1]))
    return out
def shown(m, t, prompt, result):
    lines = [f"{c} -> {short(json.dumps(whole(r), ensure_ascii=False))}" for c, r in zip(calls(m, t), result)]
    return f"Description: {sentence(prompt)}\nHeader: {header(prompt)}\nResults of the author's function:\n" + "\n".join(lines)
RULE = """A collection of short programming exercises was reviewed. For every exercise the reviewers saw the description, the function header, some calls and the results that the author's function returns for these calls.
- If a careful programmer who sees only the description, the header and the calls would return exactly these results, the description was kept as it was.
- If the results depend on something that the description does not say, the description was rewritten so that it says this. Examples: which of several tied values is returned, the order or the form of the result, a fixed text, what is returned when nothing is found, an unusual meaning of a word, a special formula."""
ASK = "Were the reviewers right to keep this description, or did it have to be rewritten? Answer with one word: kept or rewritten."
if __name__ == "__main__":
    C = {"test": load("test", "_v101"), "orig": load("orig", "_v101"), "short2": load("short2", "_ek")}
    disputed = {k.split("|")[0] for k in C["test"]}
    kept_pool = [t for t in TEST if OWN[t] and t not in disputed]; new_pool = [t for t in TEST if t in SHORTENED]
    print("examples: kept", len(kept_pool), "| rewritten", len(new_pool))
    todo = []  # (set, task, prompt text, result, kind)
    for t in TEST:
        if OWN[t]: todo.append(("test", t, TEST[t]["prompt"], SUB[t]))
    for t in SHORTENED: todo.append(("short2", t, LAB["short2"][t]["prompt"], val(LAB["short2"][t]["ref"])))
    for t in LAB["orig"]: todo.append(("orig", t, LAB["orig"][t]["prompt"], val(LAB["orig"][t]["ref"])))
    for m in C:
        for k, c in C[m].items():
            t = k.split("|")[0]
            if m == "test" and not OWN[t] or m == "short2" and t not in SHORTENED: continue
            p = TEST[t]["prompt"] if m == "test" else LAB[m][t]["prompt"]
            todo += [(m, t, p, val(c["old"])), (m, t, p, val(c["new"]))]
    rows, seen = {"a": [], "b1": [], "b2": []}, set()
    def nearest(t, prompt, pool, k=6):
        w = words(prompt); s = lambda e: (lambda o: len(w & o) / max(len(w | o), 1))(words(LAB["short2"][e]["prompt"] if pool is new_pool else TEST[e]["prompt"]))
        return sorted((e for e in pool if e != t), key=s, reverse=True)[:k][::-1]
    for m, t, p, r in todo:
        key = f"{m}|{t}|{norm(r)}"
        if key in seen or any(x is None for x in [r]): continue
        seen.add(key); case = shown(m, t, p, r); rows["a"].append({"id": key, "messages": [{"role": "user", "content": f"{RULE}\n\n{case}\n\n{ASK}"}]})
        A = [shown("test", e, TEST[e]["prompt"], SUB[e]) + "\nDecision: kept" for e in nearest(t, p, kept_pool)]
        B = [shown("test", e, LAB["short2"][e]["prompt"], SUB[e]) + f"\nDecision: rewritten\nNew description: {sentence(TEST[e]['prompt'])}" for e in nearest(t, p, new_pool)]
        for name, pairs in (("b1", zip(B, A)), ("b2", zip(A, B))):
            body = "\n\n".join(x for pair in pairs for x in pair)
            rows[name].append({"id": key, "messages": [{"role": "user", "content": f"{RULE}\n\nReviewed exercises:\n\n{body}\n\nThe next exercise:\n\n{case}\n\n{ASK}"}]})
    for v, R in rows.items():
        with open(f"{H18}/in_{v}.jsonl", "w") as f:
            for r in R: f.write(json.dumps(r) + "\n")
        print(v, len(R), "prompts, mean characters", sum(len(r["messages"][0]["content"]) for r in R) // len(R), "longest", max(len(r["messages"][0]["content"]) for r in R))
    print(rows["b1"][3]["messages"][0]["content"][:200]); print("...\n" + rows["b1"][3]["messages"][0]["content"][-1500:])
