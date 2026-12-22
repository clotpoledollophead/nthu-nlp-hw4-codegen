"""V73+ (many-shot, plain text): the solved train/dev tasks as one continuous text; the model continues it with the program of
the next exercise (no chat instructions, no thinking), so it writes in the style of the collection. Same examples, folds and
similar-example trick as ms73.py. Writes OUTDIR/pre_SET.json and OUTDIR/in_SET.jsonl for q73.py --mode raw.
Usage: [HW4_VAL=...] [HW4_CLARIFY=72] python ms73raw.py val|test OUTDIR"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parent.parent))
import common47 as C

TOP = "# Solutions to a collection of short Python exercises\n\n"


def head(r, i, question=False):
    d, sig = (r["prompt"] if question else r.get("orig_prompt", r["prompt"])).split("\n\nImplement this Python function:")
    calls = [c if len(c) <= 160 else c[:160] + " ..." for c in C.calls(r)[:3]]
    return f"## Exercise {i}\n{d.strip()}\nSignature: {sig.strip()}\nCalls: " + "; ".join(calls) + "\nSolution:\n```python\n"


full = lambda r, i: head(r, i) + r["code"].replace("\r", "").rstrip() + "\n```\n\n"
build = lambda pool: TOP + "".join(full(r, i + 1) for i, r in enumerate(pool))


def tail(r, k):
    sim = list(reversed(C.shots(r)))
    return "".join(full(s, k + 1 + j) for j, s in enumerate(sim)) + head(r, k + 1 + len(sim), True)


which, D = sys.argv[1], Path(sys.argv[2]); D.mkdir(parents=True, exist_ok=True); pre, rows = {}, []
if which == "val":
    assert C.VAL_MODE and len(C.DEV) == 134
    for f in range(5):
        mine = C.DEV[f::5]; ids = {r["task_id"] for r in mine}; pool = [r for r in C.DEV if r["task_id"] not in ids]
        pre[f"f{f}"] = build(pool); rows += [{"id": r["task_id"], "pre": f"f{f}", "tail": tail(r, len(pool))} for r in mine]
else:
    assert not C.VAL_MODE
    pre["dev"], pre["test"] = build(C.TRAIN), build(C.TRAIN + C.DEV)
    rows = [{"id": r["task_id"], "pre": "dev", "tail": tail(r, 103)} for r in C.DEV] + [{"id": r["task_id"], "pre": "test", "tail": tail(r, 134)} for r in C.TEST]
(D / f"pre_{which}.json").write_text(json.dumps(pre)); (D / f"in_{which}.jsonl").write_text("".join(json.dumps(x) + "\n" for x in rows))
print(which, len(rows), "prompts; shared parts", {k: len(v) for k, v in pre.items()}, "characters")
