"""E274: readings first. Weakness of the judges so far: they compare two values and never ask what a program must have read to return them (452: 300 or None depends only on which of the two arguments is the sale; the rule
chooser named "every part counts" instead of "order of the arguments"). Here the model first writes, for each result, the reading of the description that leads exactly to it (what each argument is, which items, which order,
which form), then the phrase on which the readings part, and only then which reading the words support. Results only, the rule cards of E268, both orders. The same text for every pair; only the pairs that the cheap signals
leave open (score of odds272.py >= LOW). Related: ClarifyGPT (arXiv 2310.10996) and SpecFix (arXiv 2505.07270) also start from what the diverging programs do, but let the user or a repair step decide.
Usage: read274.py make ODDS_test.jsonl,ODDS_lab.jsonl [LOW=-0.95] -> r_in_test.jsonl, r_in_lab.jsonl; then judge258.py new IN OUT SAMPLES 1000 HUB REV. Written with Claude."""
import os, sys; ARGD = [sys.argv[1], ",".join(os.path.abspath(p) for p in sys.argv[2].split(",")), float(sys.argv[3]) if len(sys.argv) > 3 else -0.95]; sys.argv = [sys.argv[0], "none"]; HD = os.path.dirname(os.path.abspath(__file__)); H8D = os.path.join(HD, "../e268"); os.chdir(H8D); sys.path.insert(0, H8D)
from ask268 import *
STEPS = """One of these results, both or none is what the author of the description wanted. Work in this order, one or two sentences for each point:
1. Reading A: how must the description be read so that a program returns exactly result A for these calls? Say what each argument is, what is computed or collected, and in which order and form it is returned.
2. Reading B: the same for result B.
3. The phrase of the description on which the two readings part. Quote it.
4. Which of the two readings do these words support? A reading loses if it leaves out a word of the description, or if it needs something that the description does not say.{rule}
{open}

{end}"""
OPEN_D = "Where the description really leaves a point open (such as upper or lower case, None or -1, or the order of items when no order is given), both readings are correct."
def scores(files):
    S = {}
    for p in files.split(","):
        for r in map(json.loads, open(p)): k, o = r["id"].rsplit("|", 1); S.setdefault(k, []).extend((q["a"] - q["b"]) * (1 if o == "vo" else -1) for q in r["p"])
    return {k: sum(v) / len(v) for k, v in S.items()}
if __name__ == "__main__" and ARGD[0] == "make":
    S, CH8, n = scores(ARGD[1]), json.load(open(f"{H8D}/cards268.json")), Counter(); out = {"test": [], "lab": []}
    for k, s in S.items():
        w, t, _ = k.split("|")
        if s < ARGD[2] or k not in T9 or (w == "test" and LM9["test"][t] >= LM9["cut"]): continue
        ids = CH8.get(k, []); n[w] += 1; q = STEPS.replace("{rule}", " Where one of the rules above speaks about this phrase, follow it." if ids else "").replace("{open}", OPEN_D).replace("{end}", END)
        out["test" if w == "test" else "lab"] += [{"id": f"{k}|{o}", "messages": [{"role": "user", "content": head(row_of(w, t), k, o, ids) + "\n\n" + q}]} for o in ("vo", "ov")]
    for part, L in out.items(): open(f"{HD}/r_in_{part}.jsonl", "w").write("".join(json.dumps(r) + "\n" for r in L))
    print(dict(n), "of", len(S), "pairs;", sum(map(len, out.values())), "questions"); print(out["test"][0]["messages"][0]["content"])
