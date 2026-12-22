"""Saved model answers for the V77 notebook (HW4_REUSE_DIR = reuse/). Generative AI usage: written with Claude.
repair1 = first repair round of every task; repair2 = second round of the tasks the notebook calls uncertain (7B agreement < 0.9),
taken from V52. In the leaderboard run the second round covered V61's 457 routed tasks; only 438 needs it for its answer."""
import json, os, sys
from collections import Counter
from pathlib import Path
O = Path(__file__).resolve().parents[1]; R = O / "v77nb/reuse"; R.mkdir(exist_ok=True)
J = lambda p: [json.loads(l) for l in open(p)]; T = lambda i: i.split("|")[0]
W = lambda p, xs: p.write_text("".join(json.dumps(x) + "\n" for x in xs))
for new, old in {"coder_2026": "s2_2026", "coder_2027": "s2_2027", "qwen35_out": "q35", "check_out": "q7_out"}.items():
    link = R / f"{new}.jsonl"
    if not link.exists(): link.symlink_to(f"../../v77v/{old}.jsonl")
r1 = {x["id"]: x for x in J(O / "v47/q5_out.jsonl")}; r2 = {x["id"]: x for x in J(O / "v52/q5_out.jsonl")}
# V77's q4_out holds the once-repaired programs of the tasks with a second round (vote47 repairs q4 with q5); their step-2 answers are in V47
two = {T(x["id"]) for x in J(O / "v77v/q5_out.jsonl") if x["id"] in r2 and r2[x["id"]]["texts"] == x["texts"]}
raw = {x["id"]: x for x in J(O / "v47/q4_out.jsonl")}; link = R / "qwen3_out.jsonl"
if link.is_symlink(): link.unlink()  # an earlier link to V77's file
W(link, [raw[x["id"]] if x["id"] in two else x for x in J(O / "v77v/q4_out.jsonl")])
first, second = [], []
for x in J(O / "v77v/q5_out.jsonl"):
    if x["id"] in r2 and r2[x["id"]]["texts"] == x["texts"]: first.append(r1[x["id"]]); second.append(r2[x["id"]])
    else: first.append(x)
W(R / "repair1_out.jsonl", first)
if len(sys.argv) > 1:  # ids of the uncertain tasks, written by check77.py
    keep = set(Path(sys.argv[1]).read_text().split()); second = [x for x in second if T(x["id"]) in keep]
    print("uncertain tasks", len(keep), "| without a saved second round:", sorted(keep - {T(x["id"]) for x in second}))
W(R / "repair2_out.jsonl", second); print("repair1", len(first), "repair2", len(second))
