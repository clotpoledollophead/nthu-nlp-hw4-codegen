"""E347: the reverse test (step 10: how likely is the given exact description after a program?) with examples from the test itself. Up to now Qwen3.5-9B reads six similar solved train/dev tasks before the program, and their sentences are the short original ones.
Here it reads similar tasks of the test with their exact descriptions, each with the program behind version 92's answer (e337/raw337.json: 344 tasks, almost always right), so it sees how exactly this kind of sentence is written for a program. A task is never its own
example, the same form for every task, no reference answers. Everything after the examples is the prompt of the notebook (cache/dump_reverse_MODE_r47.jsonl, written by v89nb/collect89.py).
Versions: a = the 6 most similar tasks, b = the 12 most similar ones, the most similar one last. Usage: make347.py -> in347.jsonl. Written with Claude."""
import json, re
from pathlib import Path
H = Path(__file__).resolve().parent; C = H.parent / "v89nb/cache"; POOL = json.load(open(H.parent / "e337/raw337.json")); words = lambda s: set(re.findall(r"[a-z]+", s.lower()))
head = lambda code: (re.findall(r"(?m)^def .*$", code) or [""])[-1]; PW = {t: words(d + " " + head(c)) for t, (d, c, _) in POOL.items()}; near = lambda a, b: len(a & b) / max(len(a | b), 1)
INTRO = "Programs of one collection, each followed by the sentence that says exactly what its function returns.\n\n"; START = "Program:\n```python\n"; out, n = [], {}
def examples(task, target, k):
    best = sorted((t for t in POOL if t != task and len(POOL[t][1]) < 900), key=lambda t: (-near(target, PW[t]), int(t[5:])))[:k]
    return INTRO + "".join(f"{START}{POOL[t][1].rstrip()}\n```\nDescription: {POOL[t][0]}\n\n" for t in best[::-1])
for m in ("style", "test"):
    for r in map(json.loads, open(C / f"dump_reverse_{m}_r47.jsonl")):
        task = r["key"].split("|")[0]; i = r["prefix"].rindex(START); own = r["prefix"][i:]; assert r["prefix"].startswith(INTRO) and own.endswith("Description:") and own.count(START) == 1
        target = words(r["target"] + " " + head(own))
        for v, k in (("a", 6), ("b", 12)): out.append({"id": f"{v}|{m}|{r['key']}", "prefix": examples(task, target, k) + own, "target": r["target"]}); n[v, m] = n.get((v, m), 0) + 1
(H / "in347.jsonl").write_text("".join(json.dumps(x) + "\n" for x in out)); L = sorted(len(x["prefix"]) for x in out); print(n, "characters: median", L[len(L) // 2], "longest", L[-1]); print(out[len(out) // 2]["prefix"][-1500:] + out[len(out) // 2]["target"])
