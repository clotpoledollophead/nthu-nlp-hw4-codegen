"""E-val (12-22): test-style validation set from the provided data only (data/train.jsonl 103 + data/dev.jsonl 31).
The test descriptions are rewritten MBPP descriptions: one short sentence (mean 15.7 words) that keeps the original
wording but often states the reference program's exact output convention ("return (a,b)", "zero-based", "breaking ties
by ...", "otherwise 'No'"). Qwen3-8B (one of the three pipeline models, local vLLM, thinking) sees one train/dev task's
original description, its reference code and its asserts, and rewrites the description in that style. The style
examples are 12 test descriptions (task wording only; the test has no answers). The asserts are only shown to the
rewriter, as the test's authors saw the reference program; the rewritten task keeps its own asserts for scoring.

  prep  OUT                 : rewrite prompts (ids = task ids, n = 1)
  parse IN OUT.json [--report] : q47 output -> {task_id: description}; falls back to the original description when the
                              answer is not one sentence starting like the original, or is over 45 words
Usage: python rewrite63v.py prep ../val63/rw_in.jsonl ; python rewrite63v.py parse ../val63/rw_out.jsonl ../val63/rewrites.json"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, re, statistics, sys
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
load = lambda f: [json.loads(l) for l in open(ROOT / "data" / f)]
ROWS = load("train.jsonl") + load("dev.jsonl")
TEST = load("test.jsonl")
desc = lambda r: r["prompt"].split("\n\nImplement")[0].strip()
STYLE = [desc(r) for r in TEST[::50]]  # 12 test descriptions, fixed choice (every 50th in file order)

PROMPT = """Below is a Python programming task: its description, the reference solution, and the tests the reference passes.

Description: {desc}

Reference solution:
```python
{code}
```

Tests:
{tests}

Rewrite the description in the style of these example descriptions:
{style}

Rules:
- One sentence that starts with "{prefix}". Keep it short (usually 8 to 25 words) and keep the original wording where you can.
- If the original wording leaves the reference's exact behaviour on these tests unclear or misleading (the return type or format, tuple vs list, the exact strings returned, zero- or one-based positions, inclusive or exclusive bounds, tie-breaking, ordering, what happens in an edge case), state that behaviour briefly, as some examples do. If the original wording is already clear, change little or nothing.
- Describe what the function returns, not how the reference computes it. Do not mention the test values.

Answer with the rewritten description only, on one line."""


def prefix(d):
    m = re.match(r"(Write a (?:python )?function to)", d, re.I)
    return m.group(1) if m else d.split(" ", 4)[0]


if __name__ == "__main__":
    if sys.argv[1] == "prep":
        with open(sys.argv[2], "w") as f:
            for r in ROWS:
                p = PROMPT.format(desc=desc(r), code=r["code"].rstrip(), tests="\n".join(r["test_list"]),
                                  style="\n".join(f"- {s}" for s in STYLE), prefix=prefix(desc(r)))
                f.write(json.dumps({"id": r["task_id"], "messages": [{"role": "user", "content": p}], "n": 1}) + "\n")
        print(f"rewrite prompts: {len(ROWS)}")
    elif sys.argv[1] == "parse":
        out = {x["id"]: x["texts"][0] for x in map(json.loads, open(sys.argv[2]))}
        res, fb = {}, []
        for r in ROWS:
            t = out.get(r["task_id"], "").strip().strip("`").strip()
            t = t.splitlines()[-1].strip() if t else ""
            t = re.sub(r"^(Description|Rewritten description):\s*", "", t).strip().strip('"')
            ok = t.lower().startswith(prefix(desc(r)).lower()) and len(t.split()) <= 45
            res[r["task_id"]] = t if ok else desc(r)
            if not ok:
                fb.append(r["task_id"])
        Path(sys.argv[3]).write_text(json.dumps(res, indent=1, ensure_ascii=False))
        w = [len(v.split()) for v in res.values()]
        changed = sum(res[r["task_id"]] != desc(r) for r in ROWS)
        print(f"rewrites {len(res)}, changed {changed}, fallback {len(fb)} {fb}; words mean {statistics.mean(w):.1f} "
              f"median {statistics.median(w)} (test 15.7 / 15)")
        if "--report" in sys.argv:
            for r in ROWS:
                print(f"{r['task_id']}\n  old: {desc(r)}\n  new: {res[r['task_id']]}")
