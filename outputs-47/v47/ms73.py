"""V73+ (many-shot): every solved train/dev task in one prompt, so the models see all the conventions of the collection
(return types, formats, orders, edge cases) instead of 3 examples. Inference only; the examples are the provided data.
  set test : the 600 test tasks (examples: 103 train + 31 dev, original wording) and the 31 dev tasks (train examples only)
  set val  : the 134 validation tasks (HW4_VAL: test-style wording); 5 folds, the examples are the other folds' tasks
All prompts of a set / fold share the same long beginning, so vLLM computes it once. The 3 most similar solved tasks
(the pipeline's Jaccard shots) are repeated right before the question.
Writes OUTDIR/pre_SET.json (shared beginnings) and OUTDIR/in_SET.jsonl ({id, pre, tail}).
Usage: [HW4_VAL=...] [HW4_CLARIFY=72] python ms73.py SET OUTDIR"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parent.parent))
import common47 as C

HEAD = ("Below are {k} solved exercises from the same collection as the exercise you will get at the end. They show how the "
        "authors of the collection read their descriptions: what their functions return, in which type, format and order, "
        "and how they treat edge cases.\n\n")
SIM = "\n\nThe solved exercises that are most similar to yours, again:\n\n"
ASK = "\n\n### Your exercise\n{q}\n\n{tail} Where the description leaves something open, do what the solved exercises above do in similar cases."
desc = lambda r: r.get("orig_prompt", r["prompt"])  # examples always keep the original wording


def example(r, i=None):
    d, sig = desc(r).split("\n\nImplement this Python function:")
    first = C.call_results(r, r["code"]).split("\n")[0]
    first = first if len(first) <= 200 else first[:200] + " ..."
    return (f"### Exercise {i}\n" if i else "### Exercise\n") + f"{d.strip()}\n{C.fence(r['code'])}\n{first}"


def build(rows, pool):
    return HEAD.format(k=len(pool)) + "\n\n".join(example(r, i + 1) for i, r in enumerate(pool))


def tail(r):
    sim = "\n\n".join(example(s) for s in reversed(C.shots(r)))  # the most similar one last
    return SIM + sim + ASK.format(q=C.with_calls(r), tail=C.Q3_TAIL.format(entry=r["entry_point"]))


if __name__ == "__main__":
    which, D = sys.argv[1], Path(sys.argv[2]); D.mkdir(exist_ok=True)
    pre, rows = {}, []
    if which == "val":
        assert C.VAL_MODE and len(C.DEV) == 134
        for f in range(5):
            mine = C.DEV[f::5]; ids = {r["task_id"] for r in mine}
            pool = [r for r in C.DEV if r["task_id"] not in ids]
            pre[f"f{f}"] = build(mine, pool)
            for r in mine:
                r2 = dict(r); S = C.shots(r2); assert r["task_id"] not in {s["task_id"] for s in S}
                rows.append({"id": r["task_id"], "pre": f"f{f}", "tail": tail(r)})
    else:
        assert not C.VAL_MODE
        pre["dev"], pre["test"] = build(C.DEV, C.TRAIN), build(C.TEST, C.TRAIN + C.DEV)
        rows = [{"id": r["task_id"], "pre": "dev", "tail": tail(r)} for r in C.DEV]
        rows += [{"id": r["task_id"], "pre": "test", "tail": tail(r)} for r in C.TEST]
    (D / f"pre_{which}.json").write_text(json.dumps(pre))
    (D / f"in_{which}.jsonl").write_text("".join(json.dumps(x) + "\n" for x in rows))
    print(which, len(rows), "prompts; shared parts", {k: len(v) for k, v in pre.items()}, "characters; longest own part", max(len(x["tail"]) for x in rows))
