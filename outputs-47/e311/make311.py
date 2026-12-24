"""E311: one of the three models writes the short descriptions again as exact sentences, and the examples come from the test itself. The 344 exact test descriptions show how the collection's exact sentences settle order, counting, form of the
result and special cases; E308 has a short sentence (written by Qwen3.5-9B) for each of them. For a short description Qwen3.5-9B sees the 10 most similar pairs short -> exact, then writes the exact sentence it expects (8 samples); Coder-7B
writes 5 programs for each with its usual prompt. The programs are a further witness (share with the other result minus share with step 6's) and a source of new results, never votes. A task is never its own example; no reference
answer and no hand-written sentence is involved; the same text for every task. A rewording that loses a number or a quoted text is not used (general check of the form).
Sets: test = the disputed short descriptions, orig = the disputed labelled tasks, short2 = the really shortened practice sentences (kept308.py).
Usage: make311.py ask [many] -> reword_in.jsonl (10 similar pairs) or many_in.jsonl (E311b: 45 random pairs in front of them);   make311.py solve ANSWERS.jsonl OUT.jsonl. Written with Claude."""
import json, random, re, sys; ARG = sys.argv[1:]; sys.argv = ["x"]; sys.path[:0] = ["../e213", "../e221"]
from common213 import *
from collections import Counter
H = Path(__file__).resolve().parent; S = json.load(open(O / "e308/short308.json")); KEEP = json.load(open(O / "e308/kept308.json"))
EXACT = """In a collection of small Python exercises every task was first written as one short sentence. Later the sentences were rewritten so that they say exactly what the author's function returns: which items count, where counting starts, the order, the form of the result and the special cases.
You get a short sentence, the header of the function and some calls. Decide what the author's function most likely returns, the way the authors of this collection usually write such functions, and give the exact sentence. If the short sentence is already exact, keep it.
Answer with the exact sentence alone."""
def text_of(row): return " ".join(re.sub(r"https?://\S+", "", row["prompt"].split("\n\nImplement")[0]).split())
def signature(row): return row["prompt"].split("def ")[-1].split("\n")[0].strip().rstrip(":")
def cut(x, n=160): return x if len(x) <= n else x[:n] + "..."
def with_description(row, d): return dict(row, prompt=d + "\n\nImplement" + row["prompt"].partition("\n\nImplement")[2])
def ask(row, short): return f"Short sentence: {short}\nFunction: def {signature(row)}\nCalls: " + "; ".join(cut(row["entry_point"] + re.sub(r",\s*\)$", ")", s.strip())) for s in row["inputs"][:3])
def bag(row, short): return set(re.findall(r"[a-z]+", (short + " " + row["entry_point"].replace("_", " ")).lower())) - set("write a an the python function to of in and or is given using use by with for from".split())
BAG = {t: bag(ROW[t], S[t]) for t in KEEP}
MANY = random.Random(311).sample(KEEP, 45)  # E311b: the same 45 random pairs in front of the similar ones (a wide view of the conventions; the same prefix for all tasks)
def shots(t, row, short, k=10, many=False):
    b = bag(row, short); near = sorted((x for x in KEEP if x != t), key=lambda x: (-len(b & BAG[x]) / max(1, len(b | BAG[x])), int(x[5:])))[:k][::-1]
    if many: near = [x for x in MANY if x != t and x not in near] + near
    return [m for x in near for m in ({"role": "user", "content": ask(ROW[x], S[x])}, {"role": "assistant", "content": text_of(ROW[x])})]
def exact(text): m = re.search(r"(?im)^\W*(Write a.+?)\W*$", text); return m[1].strip() + "." if m and 5 <= len(m[1].split()) <= 110 else None
def keeps(d, old): return all(x in d for x in re.findall(r"\d+(?:\.\d+)?|'[^' ][^']*'|\"[^\"]+\"", old))
if __name__ == "__main__":
    C = {m: json.load(open(O / f"v89nb/cache/comp_{m}_v.json")) for m in ("test", "orig")}; TASKS = [("test", t) for t in {k.split("|")[0] for k, c in C["test"].items() if c["own"]}] + [("orig", t) for t in {k.split("|")[0] for k in C["orig"]}] + [("short2", t) for t in KEEP]
    TASKS.sort(key=lambda x: (x[0], int(x[1][5:]))); SHORT = {("short2", t): S[t] for t in KEEP}; sent = lambda m, t: SHORT.get((m, t)) or text_of(ROW[t])
    if ARG[0] == "ask":
        rows = [{"id": f"{m}|{t}", "n": 8, "messages": [{"role": "system", "content": EXACT}, *shots(t, ROW[t], sent(m, t), many="many" in ARG), {"role": "user", "content": ask(ROW[t], sent(m, t))}]} for m, t in TASKS]
        (H / ("many_in.jsonl" if "many" in ARG else "reword_in.jsonl")).write_text("".join(json.dumps(r) + "\n" for r in rows)); print(len(rows), "descriptions:", dict(Counter(m for m, _ in TASKS))); print(json.dumps(rows[40]["messages"][-5:], indent=0))
    if ARG[0] == "solve":
        rows, n = [], Counter(); A = {r["id"]: r["texts"] for r in map(json.loads, open(ARG[1]))}
        for m, t in TASKS:
            old, row = sent(m, t), ROW[t]; good = []
            for x in A.get(f"{m}|{t}", []):
                d = exact(x); ok = bool(d) and keeps(d, old); n["used" if ok else "lost a value" if d else "no sentence"] += 1; n["unchanged"] += ok and d.lower().rstrip(".") == old.lower().rstrip("."); good += [d] if ok else []
            for j, d in enumerate(good or [old]): rows.append({"id": f"{m}|{t}|{j}", "prompt": g["chat_coder"](with_description(row, d)), "n": 5 if good else 40})
        Path(ARG[2]).write_text("".join(json.dumps(r) + "\n" for r in rows)); print(len(rows), "prompts,", dict(n))
