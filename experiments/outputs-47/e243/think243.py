"""E243b: the untrained Qwen3.5-2B with thinking on, on the same questions as the LoRA judge (same prompt text, same excluded example tasks), only for pairs with exactly one right result.
  think243.py prep               writes think243.jsonl (both orders, 2 samples each)
  think243.py score ANSWERS      share of pairs / samples in which the right result is preferred; compare with eval243.py.
Rule, written before any result (12-23 21:20): only if thinking prefers the right result at least 5 points more often than the trained judge without thinking, the small model is also trained on its own
reasoning that led to right choices. Written with Claude."""
import json, re, sys
from collections import Counter, defaultdict
from pathlib import Path
H = Path(__file__).resolve().parent; D = json.load(open(H / "data243.json")); T, S, OPT = D["tasks"], D["solved"], D["options"]; FOLD = {k.split("|")[1]: v["fold"] for k, v in T.items()}
src = (H / "lora243.py").read_text(); ASK = re.search(r'ASK = """(.*?)"""', src, re.S).group(1)
def question(key, calls, flip):
    ex = [x for x in T[key]["similar"] if FOLD[x] != T[key]["fold"]][:3]; return ASK.format(examples="\n".join(S[x] for x in ex), task=T[key]["text"], calls="\n".join(f"{c}\n  Result A: {y if flip else x}\n  Result B: {x if flip else y}" for c, x, y in calls)) + '\nEnd with one line: "Answer: A" or "Answer: B".'
if sys.argv[1] == "prep":
    n = 0
    with open(H / "think243.jsonl", "w") as f:
        for k, o in OPT.items():
            for i, j, c in o["pairs"]:
                if o["right"] in (i, j):
                    n += 1; [f.write(json.dumps({"id": f"{k}|{i}|{j}|{z}", "messages": [{"role": "user", "content": question(k, c, z)}], "n": 2, "think": 4096}) + "\n") for z in (0, 1)]
    print(n, "pairs,", 2 * n, "questions,", 4 * n, "samples"); print(question(k, c, 0))
else:
    V, cut, none = defaultdict(list), Counter(), 0
    for r in map(json.loads, open(sys.argv[2])):
        s, t, i, j, z = r["id"].split("|"); cut.update(r["cut"])
        for x in r["texts"]:
            m = re.findall(r"answer\W{0,6}\s*(?:result\s*)?\W{0,3}([AB])\b", x, re.I)
            if not m: none += 1; continue
            first = (m[-1].upper() == "A") ^ (z == "1"); V[f"{s}|{t}", int(i), int(j)].append(first == (OPT[f"{s}|{t}"]["right"] == int(i)))
    for kind in ("number", "other"): L = [v for (k, i, j), v in V.items() if OPT[k]["number"] == (kind == "number")]; print(f"{kind}: {len(L)} pairs, right result in {sum(map(sum, L)) / max(sum(map(len, L)), 1):.0%} of the samples; pairs by majority (a tie counts half) {sum((sum(v) * 2 > len(v)) + 0.5 * (sum(v) * 2 == len(v)) for v in L) / max(len(L), 1):.0%}")
    print("reasoning cut", cut[True], "of", sum(cut.values()), "| without an answer", none)
