"""E259, analysis: how well do the two views (results + rule cards; both programs without cards) and the answers with finished or cut reasoning separate right from wrong challengers? Reading list (rewritten test tasks), the
affected tasks with V85's answer as the right one, labelled tasks. Usage: look259.py ANSWERS.jsonl. Written with Claude."""
import os, sys; A9_ = os.path.abspath(sys.argv[1]); sys.argv = sys.argv[:1]; H9_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H9_, "../e248")); from eval248 import *
PR = {k: v for p in ("test_rw", "test_all", "lab", "lab2") for k, v in json.load(open(f"{O8}/e242/{p}.jsonl.pairs.json")).items()}; REF = {t: V.K(json.loads(v) if isinstance(v, str) else v) for t, v in json.load(open(f"{O8}/e209/ref.json")).items()}
KN = {"MBPP/" + t for t in "26 104 106 387 534 651 951 128 143 218 241 243 374 391 411 452 490 652 709 838 857 899 906 907".split()}; v85 = read(f"{O8}/submission-v85.csv")
def side(k):
    w, t, _ = k.split("|"); a, b = V.K(PR[k]["v87"]), V.K(PR[k]["other"])
    if w == "test": good = {V.K(v85[t])} if t in KN else OK.get(t) or set()
    else: good = {REF[t]}
    return None if (a in good) == (b in good) else b in good
rows = []
for r in map(json.loads, open(A9_)):
    k, o = r["id"].rsplit("|", 1)
    for q, c in zip(r["p"], r["cut"]):
        a, b = q.get("A", 0), q.get("B", 0)
        if a + b and side(k) is not None: rows.append((k, side(k), (b - a) / (a + b) * (1 if o.startswith("vo") else -1), "programs" if o.endswith("p") else "results + cards", "cut" if c else "finished", o[:2]))
def show(name, R):
    pos, neg = [s for _, y, s, *_ in R if y], [s for _, y, s, *_ in R if not y]
    if pos and neg: print(f"   {name:34s} answers {len(R):4d} | right challenger: {sum(s > 0 for s in pos)} of {len(pos)} chosen | V87 right: {sum(s < 0 for s in neg)} of {len(neg)} kept | separation {sum((x > y) + .5 * (x == y) for x in pos for y in neg) / (len(pos) * len(neg)):.3f}")
for part in ("test", "orig", "style"):
    R = [r for r in rows if r[0].startswith(part)]; print("==", part); show("all", R); [show(v, [r for r in R if r[3] == v]) for v in ("results + cards", "programs")]; [show(v, [r for r in R if r[4] == v]) for v in ("finished", "cut")]; [show(f"{v}, {c}", [r for r in R if r[3] == v and r[4] == c]) for v in ("results + cards", "programs") for c in ("finished", "cut")]
P_ = {}
for k, y, s, *_ in rows: P_.setdefault((k, y), []).append(s)
print("right challengers:", " ".join(f"{k.split('/')[1]}({sum(s) / len(s):+.2f}/{len(s)})" for (k, y), s in sorted(P_.items(), key=lambda z: -sum(z[1]) / len(z[1])) if y and k.startswith("test")))
print("V87 right, highest:", " ".join(f"{k.split('/')[1]}({sum(s) / len(s):+.2f}/{len(s)})" for (k, y), s in sorted(P_.items(), key=lambda z: -sum(z[1]) / len(z[1]))[:40] if not y and k.startswith("test") and sum(s) > 0))
