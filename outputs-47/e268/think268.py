"""E268, step 3: thinking mode for the uncertain pairs, results only, with the cards chosen from the difference. First stage S1 = mean of four groups: J (free analysis re-read in the positive form, and the comparison with
the chosen cards), K (picks of E255), C (movement of Coder-7B with cards), P (plain continuations of Coder-7B); pairs with S1 >= -0.25 are asked in thinking mode, two answers in each order. F = (S1 + T) / 2 >= 0.25
replaces V87's answer (rule written before any answer). Usage: think268.py make STACK_test.jsonl,STACK_lab.jsonl -> t_in.jsonl;   think268.py eval STACK.. t_q35.jsonl -> f_test.jsonl, f_lab.jsonl, t_test.jsonl,
t_lab.jsonl. Written with Claude."""
import os, sys; ARGT = [sys.argv[1]] + [",".join(os.path.abspath(p) for p in a.split(",")) for a in sys.argv[2:]]; sys.argv = [sys.argv[0]]; HT = os.path.dirname(os.path.abspath(__file__)); os.chdir(HT); sys.path.insert(0, HT)
from ask268 import *
PICK8 = """One of the two results is what the author of this description wanted. Which one does what the description says?
Look at every phrase on which the two results differ.{rule} If the description leaves such a point open, take what a careful reader of this sentence would expect.

End with one line: "Answer: A" or "Answer: B"."""
def scores(files):
    S = {}
    for p in files.split(","):
        for r in map(json.loads, open(p)): k, o = r["id"].rsplit("|", 1); S.setdefault(k, []).extend((q["a"] - q["b"]) * (1 if o == "vo" else -1) for q in r["p"])
    return {k: sum(v) / len(v) for k, v in S.items()}
if __name__ == "__main__" and ARGT[0] == "make":
    S1, CH8 = scores(ARGT[1]), json.load(open(f"{HT}/cards268.json")); rows, n = [], Counter()
    for k, s in S1.items():
        w, t, _ = k.split("|")
        if s < -0.25 or k not in T9 or (w == "test" and LM9["test"][t] >= LM9["cut"]): continue
        ids = CH8.get(k, []); n[w] += 1; rows += [{"id": f"{k}|{o}", "n": 2, "messages": [{"role": "user", "content": head(row_of(w, t), k, o, ids) + "\n\n" + PICK8.replace("{rule}", " Where one of the rules above speaks about this point, follow it." if ids else "")}]} for o in ("vo", "ov")]
    import random; random.Random(268).shuffle(rows); open(f"{HT}/t_in.jsonl", "w").write("".join(json.dumps(r) + "\n" for r in rows)); print(len(S1), "pairs with a first score;", dict(n), "go to the thinking mode,", sum(r["n"] for r in rows), "answers"); print(rows[0]["messages"][0]["content"])
if __name__ == "__main__" and ARGT[0] == "eval":
    S1, T, cut = scores(ARGT[1]), {}, [0, 0]
    for r in map(json.loads, open(ARGT[2])):
        k, o = r["id"].rsplit("|", 1); cut[0] += sum(r["cut"]); cut[1] += len(r["cut"])
        for q in r["p"]:
            a, b = q.get("A", 0), q.get("B", 0)
            if a + b: T.setdefault(k, []).append((b - a) / (a + b) * (1 if o == "vo" else -1))
    T = {k: sum(v) / len(v) for k, v in T.items()}; print("reasoning cut", cut, "| pairs", len(T))
    for name, S in (("t", T), ("f", {k: (S1[k] + T[k]) / 2 for k in T if k in S1})):
        for part in ("test", "lab"): open(f"{HT}/{name}_{part}.jsonl", "w").write("".join(json.dumps({"id": f"{k}|vo", "p": [{"a": (1 + s) / 2, "b": (1 - s) / 2, "both": 0, "neither": 0}]}) + "\n" for k, s in S.items() if (k.split("|")[0] == "test") == (part == "test")))
