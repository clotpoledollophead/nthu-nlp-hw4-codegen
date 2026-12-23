"""E277 (the user's idea: if the program is wrong, have it fixed): compare and write. Weaknesses of the thinking comparison (E259): it has to name one of the two results although it finds that neither is right (907: it writes down
the correct sequence 1, 3, 7, 9, 13, 15, 21, which no candidate program returns), and it works out calls in its head. Here Qwen3.5-9B sees the same question (description, the two results, the chosen rule cards, both orders), but
its answer is a program. Running the program shows which result it stands for: the first, the second or a new one. The same text for every pair.
Usage: write277.py make SCORES_test,SCORES_lab LOW -> x_in.jsonl;   write277.py read x_q35.jsonl -> x_test.jsonl, x_lab.jsonl (share for the other result minus share for V87's), x_new.json (new results that at least
half of a task's programs agree on). Written with Claude."""
import os, sys; ARGX = [sys.argv[1]] + [",".join(os.path.abspath(p) for p in a.split(",")) if ".jsonl" in a else a for a in sys.argv[2:]]; sys.argv = [sys.argv[0], "none"]; HX = os.path.dirname(os.path.abspath(__file__)); H8X = os.path.join(HX, "../e268"); os.chdir(H8X); sys.path.insert(0, H8X)
from ask268 import *
from collections import defaultdict
WRITE = """One of these results may be what the author of the description wanted, or neither of them is. Look at every phrase on which the two results differ and decide what it asks for.{rule} If the description leaves such a point open, take what a careful reader of this sentence would expect.

Then write the function so that it returns what you found to be right: one of the two results, or other values if neither is right. It has to work in the same way for all other arguments. Give only one ```python block with the imports that it needs, without tests or examples."""
def scores(files):
    S = {}
    for p in files.split(","):
        for r in map(json.loads, open(p)): k, o = r["id"].rsplit("|", 1); S.setdefault(k, []).extend((q["a"] - q["b"]) * (1 if o == "vo" else -1) for q in r["p"])
    return {k: sum(v) / len(v) for k, v in S.items()}
if __name__ == "__main__" and ARGX[0] == "make":
    S, CH8, low, rows, n = scores(ARGX[1]), json.load(open(f"{H8X}/cards268.json")), float(ARGX[2]), [], Counter()
    for k, s in S.items():
        w, t, _ = k.split("|")
        if s < low or k not in T9 or (w == "test" and LM9["test"][t] >= LM9["cut"]): continue
        ids = CH8.get(k, []); n[w] += 1; rows += [{"id": f"{k}|{o}", "n": 2, "messages": [{"role": "user", "content": head(row_of(w, t), k, o, ids) + "\n\n" + WRITE.replace("{rule}", " Where one of the rules above speaks about this point, follow it." if ids else "")}]} for o in ("vo", "ov")]
    import random; random.Random(277).shuffle(rows); open(f"{HX}/x_in.jsonl", "w").write("".join(json.dumps(r) + "\n" for r in rows)); print(dict(n), "pairs of", len(S), "|", sum(r["n"] for r in rows), "answers"); print(rows[0]["messages"][0]["content"])
if __name__ == "__main__" and ARGX[0] == "read":
    sys.path.insert(0, os.path.join(HX, "../e248")); from eval248 import V
    R = [r for p in ARGX[1].split(",") for r in map(json.loads, open(p))]; out = g["sandbox_pool"].map(lambda r: [g["collect_outputs"](row_of(*r["id"].split("|")[:2]), c) if (c := g["clean_code"](x, row_of(*r["id"].split("|")[:2]))) else [] for x in r["texts"]], R); L = defaultdict(list); W = defaultdict(list)
    for r, o in zip(R, out): k = r["id"].rsplit("|", 1)[0]; L[k] += o; W["|".join(k.split("|")[:2])] += [(x, V.K(y)) for x, y in zip(r["texts"], o) if y and not V.none(y)]
    new, cnt = {}, Counter()
    for part in ("test", "lab"):
        with open(f"{HX}/x_{part}.jsonl", "w") as f:
            for k, o in L.items():
                if (k.split("|")[0] == "test") != (part == "test"): continue
                a, b = V.K(P9[k]["v87"]), V.K(P9[k]["other"]); ks = [V.K(y) for y in o if y and not V.none(y)]; s = (sum(x == b for x in ks) - sum(x == a for x in ks)) / len(o); cnt.update("V87" if x == a else "other" if x == b else "new" for x in ks); f.write(json.dumps({"id": f"{k}|vo", "p": [{"a": (1 + s) / 2, "b": (1 - s) / 2, "both": 0, "neither": 0}]}) + "\n")
    known = defaultdict(set)
    for k, p in P9.items(): known["|".join(k.split("|")[:2])] |= {V.K(p["v87"]), V.K(p["other"])}
    for t, v in W.items():
        k, n = Counter(x for _, x in v).most_common(1)[0]
        if k not in known[t] and 2 * n >= len(v): new[t] = {"key": k, "n": n, "of": len(v), "code": next(c for c, x in v if x == k)}
    json.dump(new, open(f"{HX}/x_new.json", "w")); print(sum(map(len, L.values())), "programs:", dict(cnt), "| new results with at least half of the programs of a task:", {t: f"{d['n']}/{d['of']}" for t, d in new.items()})
