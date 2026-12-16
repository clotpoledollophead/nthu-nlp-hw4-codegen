"""E149 diagnosis: where could code correction help 44f? For each seed, classify 44f's wrong tasks:
  nocorr   no candidate in the pool passes the asserts
  outvoted a passing candidate exists but loses the vote
and whether the 44f winner is flagged by the debugger (crash/degenerate/partial None) or silently wrong.
Also: precision of the E141/E145 repairs (repaired code passes asserts when the original did not, and the reverse).
Usage: e149diag47.py SEED ..."""
# Generative AI usage: written with help from Claude (Anthropic).
import sys
SEEDS = [int(a) for a in sys.argv[1:]]
sys.argv = sys.argv[:1]
__file__ = "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47/e138rules47.py"
exec(open(__file__).read().split("KINDS=")[0])
def rule_w(row, o):
    if degen(row, o, "both"): return 0.1
    if o and 0 < sum(v is None for v in o) < len(o): return 0.5
    return 1
def P(tid, c):
    if (tid, c) not in cache: cache[(tid, c)] = g["passes_dev"](rows[tid], c)
    return cache[(tid, c)]
tot = collections.Counter(); wrong_tasks = collections.Counter()
for s in SEEDS:
    sc, c7 = load(R21 / f"raw-21_v21t-sc-s{s}.jsonl"), load(R21 / f"raw-21_v21t-c7-s{s}.jsonl")
    for tid, row in rows.items():
        texts = sc[tid]["greedy"] + c7[tid]["greedy"] + sc[tid]["samples"] + c7[tid]["samples"]
        codes, outs = g["run_candidates"](row, texts)
        ws = [rule_w(row, o) for o in outs]
        i = wvote(outs, ws)
        if P(tid, codes[i]): tot["right"] += 1; continue
        anyok = any(P(tid, c) for c in set(codes) if c)
        flag = "crash" if not outs[i] else ("degen" if degen(row, outs[i], "both") else
               ("pnone" if 0 < sum(v is None for v in outs[i]) < len(outs[i]) else "silent"))
        tot[("outvoted" if anyok else "nocorr", flag)] += 1; wrong_tasks[tid] += 1
    print(s, dict(tot), flush=True)
print("TOTAL", dict(tot))
print("tasks wrong in how many seeds:", sorted(wrong_tasks.items(), key=lambda x: -x[1]))
# repair precision
rp = collections.Counter()
for f in sorted((ROOT / "outputs-47").glob("rep14[15]_*_s*.json")):
    if "9999" in f.name: continue
    for tid, d in J.loads(f.read_text()).items():
        if tid not in rows: continue
        for c, r in d.items():
            if not r.get("final") or r["final"] == c: rp[(r["kind"], "unchanged")] += 1; continue
            a, b = P(tid, c), P(tid, r["final"])
            rp[(r["kind"], {(0, 1): "fixed", (1, 0): "broke", (0, 0): "still wrong", (1, 1): "still right"}[(int(a), int(b))])] += 1
print("REPAIR", sorted(rp.items()))
