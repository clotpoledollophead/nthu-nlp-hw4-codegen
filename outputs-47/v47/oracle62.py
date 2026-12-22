"""V62: brute-force oracles (after ALGO, Zhang et al. 2023): for contested tasks, Qwen3-8B writes a deliberately naive,
exhaustive implementation of the description (no expected values). vote47 --oracle adds bonus votes to the candidate
group whose outputs equal the outputs that a majority of the oracle samples agree on.

  prep DIR OUT : contested tasks of DIR's pool (dev + test; runner-up group >= RATIO of the winner's votes, failed and
                 all-None groups excluded, weights as vote47) -> OUT jsonl prompts (ids = task ids, n = 3)
Usage: python oracle62.py prep DIR OUT [RATIO]"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parent.parent))
from common47 import g, TASKS, has_program, with_calls
import rules58

TAIL = ("Write a brute-force reference implementation of `{entry}` for checking other solutions. Follow the "
        "description as literally as possible and prefer the most direct method: exhaustive search over all "
        "possibilities, step-by-step simulation, or counting by enumeration, instead of formulas or clever shortcuts. "
        "Efficiency does not matter, since the inputs are small. Keep the exact return value, type and format the "
        "description asks for. Give the final code in one ```python block with the imports it needs and no tests or "
        "examples.")

if __name__ == "__main__":
    D, OUT = Path(sys.argv[2]), sys.argv[3]
    RATIO = float(sys.argv[4]) if len(sys.argv) > 4 else 0.2
    L = lambda f, fld="samples", idf="task_id": {x[idf]: x[fld] for x in map(json.loads, open(D / f))}
    S = [L("s2_2026.jsonl"), L("s2_2027.jsonl"), L("s1.jsonl")]
    Q4 = L("q4_out.jsonl", "texts", "id"); Q5 = {x["id"]: x["texts"][0] for x in map(json.loads, open(D / "q5_out.jsonl"))}
    rows = []
    for r in TASKS:
        tid = r["task_id"]
        if not r["inputs"]:
            continue
        desc = r["prompt"].split("\n\nImplement")[0]
        items = [(t, 1) for s in S for t in s[tid]]
        for j, t in enumerate(Q4.get(tid, [])):
            ok, f = has_program(Q5.get(f"{tid}|{j}", ""), r); items.append((f if ok else g["clean_code"](t, r), 10))
        codes = [g["clean_code"](t, r) for t, _ in items]
        outs = list(g["sandbox_pool"].map(lambda c: g["collect_outputs"](r, c) if c else [], codes))
        grp = defaultdict(int)
        for o, (_, w) in zip(outs, items):
            o = rules58.normalize(desc, o)
            if o and not all(v is None for v in o):
                grp[json.dumps(o)] += w
        top = sorted(grp.values(), reverse=True)
        if len(top) > 1 and top[1] >= RATIO * top[0]:
            rows.append({"id": tid, "n": 3, "messages": [{"role": "user", "content": with_calls(r) + "\n\n"
                         + TAIL.format(entry=r["entry_point"])}]})
    open(OUT, "w").write("".join(json.dumps(x) + "\n" for x in rows))
    print(f"oracle prompts {len(rows)} (dev {sum(x['id'] in {t['task_id'] for t in TASKS[:31]} for x in rows)})")
