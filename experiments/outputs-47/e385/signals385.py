"""E385: the author question of E333 (same prompts, word for word) answered by the other two models of the pipeline. Adds their verdicts to the collected comparisons: "au_q3" (Qwen3-8B) and "au_7b" (Coder-7B), same score as in the notebook: mean over the four answers of P(only the other result is correct) - P(only the answer of step 6 is correct).
The pairs of the prompts come from v89nb/cache/dump_author_room_MODE{DUMP_TAG}.jsonl (collect89.py with DUMP=author_room). Usage: signals385.py MODE BASE_TAG OUT_TAG DUMP_TAG. Written with Claude."""
import json, os, sys
from pathlib import Path
H = Path(__file__).resolve().parent; C = H.parent / "v89nb/cache"; MODE, BASE, OUT, DUMP = sys.argv[1:5]; comp = json.load(open(C / f"comp_{MODE}{BASE}.json")); src = json.load(open(C / f"comp_{MODE}{DUMP}.json")); J = lambda f: [json.loads(l) for l in open(f)] if Path(f).exists() else []; n = {}
name = lambda k, c: (k.split("|")[0], c["new"], c["old"]); D = J(C / f"dump_author_room_{MODE}{DUMP}.jsonl")
for m in ("q3", "7b"):
    A = {r["id"]: r for r in J(H / f"out_{MODE}_{m}.jsonl")}; V = {}
    for r in D:
        if r["id"] in A: k, order = r["key"].rsplit("|", 1); V.setdefault(k, {})[order] = [(p["b"] - p["a"]) * (1 if order == "old first" else -1) for p in A[r["id"]]["p"]]
    byname = {name(k, src[k]): v for k, v in V.items() if k in src and len(v) == 2}; n[m] = 0
    for k, c in comp.items():
        v = byname.get(name(k, c))
        if v: s = [x for o in v.values() for x in o]; c[f"au_{m}"] = sum(s) / len(s); n[m] += 1
f = C / f"comp_{MODE}{OUT}.json"; f.with_suffix(".new").write_text(json.dumps(comp)); os.replace(f.with_suffix(".new"), f); (C / f"duels_{MODE}{OUT}.json").write_text("{}"); print(MODE, OUT, len(comp), "comparisons; added:", n)
