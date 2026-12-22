"""V77: brute-force programs for search tasks (after ALGO, Zhang et al. 2023, and V62), run with V76's larger limits. V62 let such
programs only support existing answers and ran them within 2 s, which stops exactly the exhaustive ones. Here, on tasks whose
description asks for a best or shortest / longest value, a number of ways or a feasibility check, they vote like the other samples.
  python bf77.py prep OUT.jsonl      test tasks of the search type (HW4_CLARIFY=74); with HW4_VAL: all validation tasks ("V:" ids)
  python bf77.py run  IN.jsonl... OUT.json   run the saved samples (HW4_SLOW=1) -> {task: [outputs per sample]}  [HW4_VAL for "V:" ids]"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parent.parent))
import common47 as C

SEARCH = re.compile(r"\b(minimum|minimal|fewest|least|smallest|maximum|maximal|longest|shortest|largest|ways|swaps?|moves|steps|operations?|jumps?|"
                    r"flips?|additions?|coins?|subsequences?|subarrays?|sub-arrays?|paths?|sequences|combinations|permutations|partition(?:ed|ing)?|"
                    r"impossible|possible|can be (?:formed|made|obtained|represented|split|divided|converted|rearranged))\b", re.I)
TAIL = ("Write a brute-force reference implementation of `{entry}` for checking other solutions. Follow the description as literally as "
        "possible and prefer the most direct method: exhaustive search over all possibilities, step-by-step simulation, or counting by "
        "enumeration, instead of formulas or clever shortcuts. Efficiency does not matter, since the inputs are small. Keep the exact return "
        "value, type and format the description asks for. Give the final code in one ```python block with the imports it needs and no tests "
        "or examples.")
D = lambda r: r["prompt"].split("\n\nImplement")[0]
PRE = "V:" if C.VAL_MODE else ""
ROWS = C.DEV if C.VAL_MODE else C.TEST

if __name__ == "__main__":
    if sys.argv[1] == "prep":
        rows = [r for r in ROWS if r["inputs"] and (C.VAL_MODE or SEARCH.search(D(r)))]
        rows.sort(key=lambda r: not SEARCH.search(D(r)))  # search tasks first
        with open(sys.argv[2], "a") as f:
            for r in rows:
                f.write(json.dumps({"id": PRE + r["task_id"], "search": bool(SEARCH.search(D(r))), "messages": [{"role": "user", "content":
                                    C.with_calls(r) + "\n\n" + TAIL.format(entry=r["entry_point"])}]}) + "\n")
        print(f"{'validation' if C.VAL_MODE else 'test'}: {len(rows)} prompts, {sum(bool(SEARCH.search(D(r))) for r in rows)} search tasks")
    else:
        import rules58 as R58
        R58.SET_ORDER = True
        g = C.g; BY = {PRE + r["task_id"]: r for r in ROWS}; out = Path(sys.argv[-1])
        jobs = [(x["id"], t) for p in sys.argv[2:-1] for x in map(json.loads, open(p)) if x["id"] in BY for t in x["texts"]]
        codes = [(i, g["clean_code"](t, BY[i])) for i, t in jobs]
        outs = list(g["sandbox_pool"].map(lambda x: g["collect_outputs"](BY[x[0]], x[1]) if x[1] else [], codes))
        res = {}
        for (i, _), o in zip(codes, outs):
            res.setdefault(i, []).append(R58.normalize(D(BY[i]), o) if o else [])
        out.write_text(json.dumps(res)); print(f"{len(res)} tasks, {len(outs)} programs, {sum(not o for o in outs)} without outputs")
