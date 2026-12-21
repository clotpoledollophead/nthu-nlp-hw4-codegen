"""V31: REPRODUCE.md steps 3 and the final vote.

route : tasks where the largest output group among step 1's 10 candidates and the seed-2026 step-2 20 candidates holds
        under 90% of those 30 candidates -> written to --route-out (step 4 runs on them)
vote  : every candidate runs on the task's inputs in the sandbox; identical outputs form a group; 1.5B and 7B candidates
        get 1 vote each, Qwen3 candidates 10 each; the group with the most votes wins (ties: the earlier candidate);
        groups whose outputs are None on every input do not count. Writes the test CSV (--csv) and scores the
        51 offline tasks (dev 31 + holdout 20) per stage.
Usage: python vote31.py --s1 A.jsonl --s2a B.jsonl --s2b C.jsonl [--s4 D.jsonl] [--route-out ids.txt] [--csv OUT.csv]
"""
# Generative AI usage: written with help from Claude (Anthropic).
import argparse, csv, json, os
from collections import Counter
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
ap = argparse.ArgumentParser()
ap.add_argument("--s1", required=True); ap.add_argument("--s2a", required=True); ap.add_argument("--s2b", required=True)
ap.add_argument("--s4"); ap.add_argument("--route-out"); ap.add_argument("--csv"); ap.add_argument("--share", type=float, default=0.9)
# V34/V35: extra candidate pools (e.g. 53h's V21-prompt pool, step-back) join the final vote only, EXTRA_W votes each;
# routing is unchanged (still step 1 + seed-2026 step 2)
# V36: --spec applies 53h's E185 spec veto (spec_check.py): if at least one candidate passes, candidates whose outputs
# break a description-phrase shape rule get weight 0
ap.add_argument("--spec", action="store_true")
ap.add_argument("--s4-w", type=float, default=10, help="votes per Qwen3 candidate (weight sweep)")
ap.add_argument("--extra", default=""); ap.add_argument("--extra-w", type=float, default=1.0)
args = ap.parse_args()
os.environ.setdefault("HW4_DATA_DIR", str(ROOT / "data")); os.environ.setdefault("HW4_OUTPUT_DIR", "/tmp")
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text()); src = lambda i: "".join(nb["cells"][i]["source"])
g = {}; exec(src(3), g); exec(src(9), g); exec(src(10), g); exec(src(12).split("\n\ndef report")[0], g)
HOLDOUT = {"MBPP/726", "MBPP/611", "MBPP/781", "MBPP/767", "MBPP/606", "MBPP/735", "MBPP/800", "MBPP/630",
           "MBPP/615", "MBPP/759", "MBPP/801", "MBPP/784", "MBPP/631", "MBPP/629", "MBPP/799", "MBPP/626",
           "MBPP/740", "MBPP/809", "MBPP/802", "MBPP/745"}
load = lambda p: {x["task_id"]: x["greedy"] + x["samples"] for x in map(json.loads, open(p))} if p else {}
S1, S2A, S2B, S4 = load(args.s1), load(args.s2a), load(args.s2b), load(args.s4)
EX = [load(p) for p in args.extra.split(",") if p]
test = list(g["questions"])
offline = list(g["dev_rows"]) + [r for r in g["train_rows"] if r["task_id"] in HOLDOUT]


def groups(outs, ws):
    c, first = Counter(), {}
    for i, (o, w) in enumerate(zip(outs, ws)):
        if o and any(v is not None for v in o):  # failed ([]) and all-None candidates do not count
            k = json.dumps(g["canonical"](o), sort_keys=True); c[k] += w; first.setdefault(k, i)
    return c, first


def win(outs, ws):
    c, first = groups(outs, ws)
    return first[max(c, key=lambda k: (c[k], -first[k]))] if c else None


import sys; sys.path.insert(0, str(ROOT / "outputs-47")); import spec_check as _sc
routed, rows_out, stats = [], [], Counter()
for r in test + offline:
    tid = r["task_id"]; is_test = "inputs" in r
    row = r if is_test else dict(r, inputs=g["assert_inputs"](r))
    s1, s2a, s2b, s4 = S1.get(tid, []), S2A.get(tid, []), S2B.get(tid, []), S4.get(tid, [])
    ex = [t for E in EX for t in E[tid]]
    texts = s1 + s2a + s2b + s4 + ex
    codes, outs = g["run_candidates"](row, texts) if row["inputs"] else ([g["clean_code"](t, row) for t in texts], [[]] * len(texts))
    n1, n2a, n2b = len(s1), len(s2a), len(s2b)
    c30, _ = groups(outs[:n1 + n2a], [1] * (n1 + n2a))
    if not c30 or max(c30.values()) < args.share * (n1 + n2a):
        routed.append(tid)
    n4 = len(s4)
    ws = [1] * (n1 + n2a + n2b) + [args.s4_w] * n4 + [args.extra_w] * len(ex)
    if args.spec and is_test:  # E185 rule as in sub142.py SPEC=1 (descriptions are the test prompts)
        desc = r["prompt"].split("\n\nImplement")[0]
        bad = [bool(o) and bool(_sc.violations(desc, row["inputs"], o)) for o in outs]
        if any(o and not b for o, b in zip(outs, bad)) and any(bad):
            outs = [None if b else o for o, b in zip(outs, bad)]; ws = [0 if b else x for b, x in zip(bad, ws)]
            stats["spec_vetoed"] += 1
    w = win(outs, ws)
    if is_test:
        rows_out.append((tid, json.dumps(outs[w] if w is not None else [], ensure_ascii=True, allow_nan=False)))
        stats["test_failed"] += w is None
    else:  # offline score per stage
        stages = {"step1": (0, n1), "step2_s2026": (n1, n1 + n2a), "steps1-2": (0, n1 + n2a + n2b)}
        if ex: stages["extra_only"] = (n1 + n2a + n2b + n4, len(texts))
        for name, (a, b) in stages.items():
            k = win(outs[a:b], [1] * (b - a))
            stats[name] += k is not None and g["passes_dev"](row, codes[a + k])
        stats["final"] += w is not None and g["passes_dev"](row, codes[w])
        stats["cover"] += any(g["passes_dev"](row, c) for c in dict.fromkeys(codes))
        stats["offline_routed"] += tid in routed
print(f"offline {len(offline)}: " + " | ".join(f"{k} {stats[k]}" for k in
      ("step1", "step2_s2026", "steps1-2") + (("extra_only",) if EX else ()) + ("final", "cover", "offline_routed")))
print(f"routed {len(routed)} of {len(test) + len(offline)} (test {sum(t in {q['task_id'] for q in test} for t in routed)}); "
      f"step-4 candidates for {len(S4)} tasks; test failed {stats['test_failed']}"
      + (f"; spec veto on {stats['spec_vetoed']} test tasks" if args.spec else ""))
if args.route_out:
    Path(args.route_out).write_text("\n".join(routed) + "\n")
if args.csv:
    with open(args.csv, "w", newline="") as f:
        wr = csv.writer(f); wr.writerow(("task_id", "outputs")); wr.writerows(rows_out)
    print(f"wrote {args.csv}")
