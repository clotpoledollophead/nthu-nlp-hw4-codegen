"""E347: puts the new reverse scores into the comparisons (field "reverse" of cache/comp_MODE{OUT}.json) and prints how well they separate. Same formula as in the notebook: log of the mean probability over the typical programs, difference / 8 -> tanh.
Usage: score347.py [BASE_TAG]; env SUF = ending of the new tags (for another base). Written with Claude."""
import json, math, os, sys
from pathlib import Path
H = Path(__file__).resolve().parent; C = H.parent / "v89nb/cache"; BASE = sys.argv[1] if len(sys.argv) > 1 else "_n92"; SUF = os.environ.get("SUF", ""); LL = {}
for file, letter in (("out347", None), ("out347_7b", "7"), ("out347_q3", "8")):  # 7, 8: version b read by Coder-7B / Qwen3-8B
    for r in map(json.loads, open(H / f"{file}.jsonl")) if (H / f"{file}.jsonl").exists() else (): v, m, name = r["id"].split("|", 2); LL.setdefault((letter or v, m, name.rsplit("|", 1)[0]), []).append(r["ll"])
mean = lambda x: max(x) + math.log(sum(math.exp(a - max(x)) for a in x) / len(x)); lo = lambda s: 8 * math.atanh(max(-.999999, min(.999999, s)))
for v, tag in (("a", "_ra"), ("b", "_rb"), ("ab", "_rab"), ("bo", "_rbo"), ("7", "_r7"), ("8", "_r8"), ("b78", "_r78")):  # ab = mean of a and b, bo = mean of b and the present test (log-odds), 7 / 8 = version b read by the other two models, b78 = mean of all three models
    for m in ("style", "test", "orig"):
        comp = json.load(open(C / f"comp_{m}{BASE}.json")); n = 0; at = {(k.split("|")[0], c["new"]): k for k, c in json.load(open(C / f"comp_{m}_n92.json")).items()}  # the same result can have another number in another version, so rivals are matched by their results
        for k, c in comp.items():
            if m == "orig" or c["own"]: continue
            k = at.get((k.split("|")[0], c["new"]))
            if k is None: continue
            d = [mean(LL[x, m, k]) - mean(LL[x, m, k.split("|")[0] + "|answer"]) for x in v if x != "o" and (x, m, k) in LL and (x, m, k.split("|")[0] + "|answer") in LL]
            if not d: continue
            if "o" in v and c.get("reverse") is not None: d.append(lo(c["reverse"]))
            c["reverse"] = math.tanh(sum(d) / len(d) / 8); n += 1
        f = C / f"comp_{m}{tag}{SUF}.json"; f.write_text(json.dumps(comp)); (C / f"duels_{m}{tag}{SUF}.json").write_text("{}"); print(v, m, n, "of", len(comp), "comparisons")
