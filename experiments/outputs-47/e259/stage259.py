"""E259: second stage for the comparison. The quick judge of E258 (no hidden reasoning, 8 answers per pair and prompt) finds every task in which a challenger might be right; only the pairs with a mean score of at least
FIRST go to the reasoning mode, with the same question (typed results, chosen rule cards), and it has to name one of the two results. The probabilities of the letters A and B are read after its reasoning
(worker226.py). Pairs: rewritten test tasks, labelled tasks in both wordings. The same text for every task, both orders.
Usage: stage259.py make  -> s2_in.jsonl;   stage259.py eval ANSWERS.jsonl [ANSWERS.jsonl] -> S = (S1 + S2) / 2 >= 0.25 replaces V87's answer (rule of E254/E258). Written with Claude."""
import os, sys; ARG9 = sys.argv[1:]; sys.argv = [sys.argv[0], "short"]; sys.path[:0] = ["../e258", "../e257"]
from ask258 import *
from collections import defaultdict
HS = Path(__file__).resolve().parent; FIRST = -0.25
def quick(files=("jshort", "jcards")):
    """Mean score of the quick judge per pair (E254's score: P(only V87's result contradicts) - P(only the challenger contradicts))."""
    T = {}
    for f in files:
        for part in ("test", "lab"):
            p = O / (f"{f}_{part}.jsonl" if "/" in f else f"e258/{f}_{part}.jsonl")
            for r in map(json.loads, open(p)) if p.exists() else ():
                k, order = r["id"].rsplit("|", 1); T.setdefault(k, {}).setdefault(f, []).extend((q["a"] - q["b"]) * (1 if order == "vo" else -1) for q in r["p"])
    return {k: sum(sum(v) / len(v) for v in d.values()) / len(d) for k, d in T.items()}
PICK9 = f"""One of the two results is what the author of this description wanted. Which one does what the description says? {SAME}
Look at every phrase on which the two results differ. If the description leaves such a point open, take what a careful reader of this sentence would expect.

End with one line: "Answer: A" or "Answer: B"."""
def question2(row, k, order, ids): x = question9(row, k, order, ids, "short"); return x[:x.index("Which result does what the description says?")] + PICK9
PICKP = PICK9.replace("One of the two results is what the author", "One of the two programs returns what the author").replace("on which the two results differ", "on which the two programs differ").replace("End with", "The programs were run, so the results above are certain; judge what the programs do.\n\nEnd with")
def question2p(row, k, order, ids): x = questionP(row, k, order, ids); return x[:x.index("Which program does what the description says?")] + PICKP  # with the two programs (E260)
if __name__ == "__main__" and ARG9[0] == "make":  # make [results|prog|both] [signal files of the first stage, default jshort jcards]; both = two different views, so that their mistakes differ: one half of the answers sees the results and the chosen rule cards, the other half the two programs and no cards
    form = ARG9[1] if len(ARG9) > 1 and ARG9[1] in ("results", "prog", "both") else "results"; S1 = quick([a for a in ARG9[1:] if a != form] or ("jshort", "jcards")); json.dump(S1, open(HS / "s1.json", "w")); CH9 = defaultdict(list) if "nocards" in ARG9 else choices(); rows = []; n = Counter()
    for k, s in S1.items():
        if s < FIRST or (k.startswith("test") and LM9["test"][k.split("|")[1]] >= LM9["cut"]): continue
        w, t, _ = k.split("|"); n[w] += 1
        for f, Q2, m in ((("", question2, 1), ("p", question2p, 1)) if form == "both" else (("", question2, 2),) if form == "results" else (("p", question2p, 2),)):
            rows += [{"id": f"{k}|{order}{f}", "n": m, "messages": [{"role": "user", "content": Q2(row_of(w, t), k, order, [] if form == "both" and f == "p" else CH9[w, t])}]} for order in ("vo", "ov")]
    import random; random.Random(259).shuffle(rows); rows.sort(key=lambda r: r["id"].startswith("orig")); (HS / "s2_in.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows)); print(len(S1), "pairs with a quick score;", dict(n), "pairs go to the second stage,", sum(r["n"] for r in rows), "samples per model"); print(next(r for r in rows if r["id"].endswith("p") or form == "results")["messages"][0]["content"])
if __name__ == "__main__" and ARG9[0] == "eval":
    S1 = json.load(open(HS / "s1.json")); T = {}; cut = [0, 0]
    for p in ARG9[1:]:
        for r in map(json.loads, open(p)):
            k, order = r["id"].rsplit("|", 1); cut[0] += sum(r["cut"]); cut[1] += len(r["cut"])
            for q in r["p"]:
                a, b = q.get("A", 0), q.get("B", 0)
                if a + b: T.setdefault(k, {}).setdefault(p, []).append((b - a) / (a + b) * (1 if order.startswith("vo") else -1))
    S2 = {k: sum(sum(v) / len(v) for v in d.values()) / len(d) for k, d in T.items()}; print("reasoning cut", cut, "| pairs", len(S2))
    for name, S in (("quick judge alone (S1)", S1), ("reasoning alone (S2)", S2), ("mean of both", {k: (S1[k] + S2[k]) / 2 for k in S2 if k in S1})):
        for part in ("test", "lab"): (HS / f"score_{name.split()[0]}_{part}.jsonl").write_text("".join(json.dumps({"id": f"{k}|vo", "p": [{"a": (1 + s) / 2, "b": (1 - s) / 2, "both": 0, "neither": 0}]}) + "\n" for k, s in S.items() if (k.split("|")[0] == "test") == (part == "test")))
