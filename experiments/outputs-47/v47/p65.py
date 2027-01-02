"""P65: Qwen3.5-9B pilot. Same step-4 prompt (chat_q3, thinking, n=4, T=0.6) for Qwen3-8B and Qwen3.5-9B on
  V|<id> : the 134 E198 tasks (train + dev with Qwen3-rewritten test-style descriptions; HW4_VAL)
  D|<id> : the 31 dev tasks with their original descriptions
and score every single sample against real answers: passes the task's asserts, and exact JSON equality with the
reference program's outputs on the assert arguments (Kaggle-style; tasks whose reference has no outputs skipped).
  prep OUT.jsonl
  score OUT_QWEN3.jsonl OUT_QWEN35.jsonl
Run with HW4_VAL=../val63/rewrites.json."""
# Generative AI usage: written with help from Claude (Anthropic).
import json, os, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parent.parent))
import common47 as C

VAL = {r["task_id"]: r for r in C.DEV}  # HW4_VAL mode: DEV = the 134 rewritten tasks
DEVO = {r["task_id"]: dict(r, prompt=r["orig_prompt"]) for r in C.DEV if r["task_id"] in {x["task_id"] for x in C.g["dev_rows"]}}
ROWS = {**{f"V|{t}": r for t, r in VAL.items()}, **{f"D|{t}": r for t, r in DEVO.items()}}
assert C.VAL_MODE and len(VAL) == 134 and len(DEVO) == 31

if sys.argv[1] == "prep":
    with open(sys.argv[2], "w") as f:
        for k, r in ROWS.items():
            f.write(json.dumps({"id": k, "messages": C.chat_q3(r), "n": 4}) + "\n")
    print(f"P65 prompts {len(ROWS)}")
else:
    g = C.g
    ref = {k: json.dumps(g["collect_outputs"](r, r["code"])) for k, r in ROWS.items()}
    res = {}
    for name, f in zip(("qwen3", "qwen3.5"), sys.argv[2:4]):
        st, per = Counter(), {}
        for x in map(json.loads, open(f)):
            r = ROWS[x["id"]]; part = x["id"][0]
            codes = [g["clean_code"](t, r) for t in x["texts"]]
            outs = list(g["sandbox_pool"].map(lambda c: g["collect_outputs"](r, c) if c else [], codes))
            ok_a = [bool(c) and g["passes_dev"](r, c) for c in codes]
            ok_j = [ref[x["id"]] not in ("[]", "null") and json.dumps(o) == ref[x["id"]] for o in outs]
            per[x["id"]] = (sum(ok_a), sum(ok_j), len(codes))
            st[part, "n"] += len(codes); st[part, "a"] += sum(ok_a); st[part, "j"] += sum(ok_j)
            st[part, "cut"] += sum(x["cut"]); st[part, "tok"] += sum(x["think_tokens"])
        res[name] = per
        for part, label in (("V", "E198 134 (test-style)"), ("D", "dev 31 (original)")):
            n = max(st[part, "n"], 1)
            print(f"{name:8s} {label}: asserts {st[part, 'a']}/{n} = {st[part, 'a'] / n:.1%}, JSON {st[part, 'j']}/{n} = "
                  f"{st[part, 'j'] / n:.1%}, cut {st[part, 'cut'] / n:.1%}, think tokens {st[part, 'tok'] / n:.0f}")
    a, b = res["qwen3"], res["qwen3.5"]
    both = sorted(set(a) & set(b))
    better = [k for k in both if b[k][1] > a[k][1]]; worse = [k for k in both if b[k][1] < a[k][1]]
    print(f"per task (JSON-correct samples of 4): qwen3.5 more on {len(better)}, fewer on {len(worse)}, same on "
          f"{len(both) - len(better) - len(worse)}")
    print("  more:  " + " ".join(f"{k}({a[k][1]}->{b[k][1]})" for k in better))
    print("  fewer: " + " ".join(f"{k}({a[k][1]}->{b[k][1]})" for k in worse))
