"""E247: draft of V89: V88's learned vote on test tasks in the collection's own wording, V87 elsewhere. The groups come from split247.json (or word_7b.json with "lm"). Same steps for every task.
Usage: apply247.py OUT.csv [nb|lm]. Written with Claude."""
import csv, json, re, sys
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; csv.field_size_limit(10**9); read = lambda p: {r["task_id"]: r["outputs"] for r in csv.DictReader(open(p))}
def groups(kind):
    """(score of every test task, cut); at or above the cut = own wording."""
    if kind == "nb": d = json.load(open(H / "split247.json")); return d["test"], d["cut"]
    R = json.load(open(H / "word_7b.json")); own = {json.loads(l)["task_id"] for f in ("train", "dev") for l in open(O.parent / f"data/{f}.jsonl")}; f = lambda r: r[0] - r[1]; held = sorted(f(R[t]) for t in own if t in R); return {t: f(r) for t, r in R.items() if t not in own}, held[len(held) // 10]
if __name__ == "__main__":
    out, kind = sys.argv[1], (sys.argv[2:] or ["nb"])[0]; S, cut = groups(kind); a, b, v85 = read(O / "submission-v87.csv"), read(O / "submission-v88.csv"), read(O / "submission-v85.csv"); same = lambda x, y: json.loads(x) == json.loads(y); own = {t for t in S if S[t] >= cut}; new = {t: b[t] if t in own else a[t] for t in a}; KN = [f"MBPP/{t}" for t in "106 143 651 709 951 490 906 374 26 104 534 391 857 411 387 243 652 218 899 838 907 128 241 452".split()]
    with open(out, "w", newline="") as f: w = csv.DictWriter(f, ["task_id", "outputs"], lineterminator="\n"); w.writeheader(); w.writerows({"task_id": t, "outputs": new[t]} for t in a)
    ch = [t for t in a if not same(a[t], new[t])]; print(f"{kind}: {len(own)} of {len(S)} test tasks in the own wording | V89 draft differs from V87 on {len(ch)}: {' '.join(t[5:] for t in ch)} | V88's other changes stay out: {' '.join(t[5:] for t in a if not same(a[t], b[t]) and t not in own)} | like V85 on the 24 affected tasks: {sum(same(new[t], v85[t]) for t in KN)} (V87: {sum(same(a[t], v85[t]) for t in KN)})")
