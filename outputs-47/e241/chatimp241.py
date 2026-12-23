"""Do V87's own programs (chat answers for the test tasks) miss standard imports too? Counts the programs that imports241.py would change and what they return with the imports. Usage: chatimp241.py. Written with Claude."""
import sys; sys.path.insert(0, "../e233"); import eval233 as Q3, json
from collections import Counter
from pathlib import Path
from imports241 import add_imports
R = Path("../v87nb/reuse87"); g, V = Q3.g, Q3.V; rd = lambda f: [json.loads(l) for l in open(R / f)]; T = {r["task_id"]: r for r in map(json.loads, open("../../data/test.jsonl"))}
if __name__ == "__main__":
    src = {}
    for f in ("coder_2026.jsonl", "coder_2027.jsonl"):
        for r in rd(f): src.setdefault("7B", []).extend((r["task_id"], x) for x in r["samples"])
    for n, f in (("Qwen3-8B first", "qwen3_out.jsonl"), ("Qwen3-8B repair", "repair1_out.jsonl"), ("Qwen3-8B repair 2", "repair2_out.jsonl"), ("Qwen3.5-9B", "qwen35_out.jsonl")): src[n] = [(r["id"].split("|")[0], x) for r in rd(f) for x in r["texts"]]
    for n, L in src.items():
        L = [(t, g["clean_code"](x, T[t])) for t, x in L if t in T]; ch = [(t, c) for t, c in L if add_imports(c) != c]; jobs = sorted(set(ch)); a = dict(zip(jobs, g["sandbox_pool"].map(lambda j: g["collect_outputs"](T[j[0]], j[1]), jobs))); b = dict(zip(jobs, g["sandbox_pool"].map(lambda j: g["collect_outputs"](T[j[0]], add_imports(j[1])), jobs))); none = lambda o: not o or all(v is None for v in o)
        print(f"{n:18s} {len(L):6d} programs, {len(ch):4d} miss an import ({len({t for t, _ in ch})} tasks); without a result {sum(none(a[j]) for j in ch)} -> {sum(none(b[j]) for j in ch)} | most affected tasks:", Counter(t[5:] for t, c in ch if none(a[t, c]) and not none(b[t, c])).most_common(8))
