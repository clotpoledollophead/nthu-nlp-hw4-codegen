"""E441: L3 = tanh(mean over the three models of the difference in log-probability / 8). Coder-7B: mean of the two prompts of E432 (similar and random solved tasks); Qwen3.5-9B and Qwen3-8B: similar ones only. Rule as in E432 (EXPERIMENTS.md, 12-26 07:35 and 17:37): P + J + L3 against P + J at least +0.02 on average, neither set below -0.01; then the nested
check of choose369.py on the comp files written here (tag _bL3, field au_room). Usage: eval441.py. Generative AI usage: written with help from Claude."""
import json, math, os, sys
H1_ = os.path.dirname(os.path.abspath(__file__)); O1_ = os.path.dirname(H1_); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{O1_}/v89nb")
from score89 import BE, L, SAME, V, lo, signal
KEEP1 = set(json.load(open(f"{O1_}/e308/kept308_form.json"))) - {f"MBPP/{x}" for x in "143 159 452 857 838".split()}; INDEX = json.load(open(f"{O1_}/e432/index432.json")); LL = {}; key_ = lambda v: V.K(json.loads(v))
for model, f in (("7b", "e432/out432"), ("q35", "e441/out_q35"), ("q3", "e441/out_q3")):
    if os.path.exists(f"{O1_}/{f}.jsonl"):
        for r in map(json.loads, open(f"{O1_}/{f}.jsonl")): m, t, res, n, name = INDEX[r["id"]]; d = LL.setdefault((model, m, t, key_(res) if res.startswith(("[", "{")) else res), {}); d[name] = max(d.get(name, -1e9), r["ll"])
def one(model, m, t, r): d = LL.get((model, m, t, r)); need = ("near", "rand") if model == "7b" else ("near",); return None if not d or any(n not in d for n in need) else sum(d[n] for n in need) / len(need)
def L3(m, k, c, models=("7b", "q35", "q3")):
    """The evidence for the other result, None if a program is missing."""
    t = k.split("|")[0]; g = [(one(x, m, t, key_(c["old"])), one(x, m, t, key_(c["new"]))) for x in models]; return None if any(a is None or b is None for a, b in g) else math.tanh(sum(b - a for a, b in g) / len(g) / 8)
def auc(a, b): return sum((x > y) + (x == y) / 2 for x in a for y in b) / (len(a) * len(b)) if a and b else float("nan")
if __name__ == "__main__":
    D1 = {m: json.load(open(f"{O1_}/v89nb/cache/comp_{m}{t}.json")) for m, t in (("test", "_v101"), ("orig", "_v101"), ("short2", "_ek"))}; D1 = {m: {k: c for k, c in D.items() if (m != "short2" or k.split("|")[0] in KEEP1) and (m != "test" or c["own"])} for m, D in D1.items()}
    for models in (("7b", "q35", "q3"), ("7b",), ("q35",), ("q3",)):
        d, out = [], []
        for m in ("orig", "short2"):
            R, W, none = [], [], 0
            for k, c in D1[m].items():
                t = k.split("|")[0]
                if m == "orig" and t in BE: continue
                ref = V.K(L[m][t]["ref"]); a, b = key_(c["new"]) == ref, key_(c["old"]) == ref
                if a == b: continue
                x = L3(m, k, c, models); none += x is None; s = lo(signal(c, "P") or 0) + SAME * lo(signal(c, "J") or 0); (R if a else W).append((x or 0, s, s + SAME * lo(x or 0)))
            v = [auc([r[i] for r in R], [r[i] for r in W]) for i in range(3)]; d.append(v[2] - v[1]); out.append(f"{m}: alone {v[0]:.3f}, P+J {v[1]:.3f}, with L {v[2]:.3f} ({len(R)}/{len(W)}, no score {none})")
        print("+".join(models), "|", " | ".join(out), f"| mean gain {sum(d) / 2:+.3f}", ("PASSED the first half" if sum(d) / 2 >= 0.02 and min(d) >= -0.01 else "failed") if len(models) == 3 else "")
    for m, D in D1.items(): json.dump({k: {**c, "au_room": L3(m, k, c)} for k, c in D.items()}, open(f"{O1_}/v89nb/cache/comp_{m}_bL3.json", "w"))
