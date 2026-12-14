"""E135: multi-prompt ensemble per model (QualityFlow 2501.17167; diverse prompts beat one repeated prompt, 2604.02450).
Builds mixed candidate pools from runs that already exist (V21 prompt, repeat2, docstring, RE2) and writes them as raw
files raw-21_<m>-<mix>-<set>-s<k>.jsonl for e125score47.py. No generation."""
# Generative AI usage: written with help from Claude (Anthropic).
import json
from pathlib import Path
R = Path("/home/S115065538/nthu-nlp-hw4-codegen/outputs-21")
BASE = {"orig": {"sc": ["raw-21_seed-coder-8b.jsonl", "raw-21_seed-coder-8b-s1.jsonl"], "c7": ["raw-21_coder-7b-s0.jsonl", "raw-21_coder-7b-s1.jsonl"]},
        "rwD": {"sc": ["raw-21_seed-coder-8b-rwD-s0.jsonl", "raw-21_seed-coder-8b-rwD-s1.jsonl"], "c7": ["raw-21_coder-7b-rwD-s0.jsonl", "raw-21_coder-7b-rwD-s1.jsonl"]}}
BEST = {"c7": "docstring", "sc": "repeat2"}  # best single format by greedy (E127-E129)
load = lambda p: {json.loads(l)["task_id"]: json.loads(l) for l in open(p)}
for m in ("c7", "sc"):
    for st in ("orig", "rwD"):
        for k in (0, 1):
            F = {"plain": load(R / BASE[st][m][k])}
            for f in ("repeat2", "docstring", "re2"):
                F[f] = load(R / f"raw-21_{m}-{f}-{st}-s{k}.jsonl")
            mixes = {
                "mix4": ("plain", lambda t: sum((F[f][t]["samples"][:2] for f in ("plain", "repeat2", "docstring", "re2")), [])),
                "mix4g": (BEST[m], lambda t: sum((F[f][t]["samples"][:2] for f in ("plain", "repeat2", "docstring", "re2")), [])),
                "mixrd": (BEST[m], lambda t: F["repeat2"][t]["samples"][:4] + F["docstring"][t]["samples"][:4]),
                "union": (BEST[m], lambda t: sum((F[f][t]["samples"] for f in ("plain", "repeat2", "docstring", "re2")), [])),
                "union3": (BEST[m], lambda t: sum((F[f][t]["samples"] for f in ("repeat2", "docstring", "re2")), [])),
            }
            for name, (gf, samp) in mixes.items():
                with open(R / f"raw-21_{m}-{name}-{st}-s{k}.jsonl", "w") as fh:
                    for t in F["plain"]:
                        fh.write(json.dumps({"task_id": t, "greedy": F[gf][t]["greedy"], "samples": samp(t)}) + "\n")
print("ok")
