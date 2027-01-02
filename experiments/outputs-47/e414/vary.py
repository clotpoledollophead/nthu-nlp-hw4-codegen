"""E414, analysis without a graphics card: do right results differ more between the calls than wrong ones? Every comparison in which one side is right
(practice labels, train/dev references). Features: number of different results, and results that say nothing (None, False, 0, '', [], or the first argument
itself). Written with Claude."""
import ast, collections, json, math, os, sys
H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7)
__file__ = f"{O7}/e396/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\"")[0], __file__, "exec"), globals())
KEPT9 = set(json.load(open(f"{O7}/e308/kept308_form.json"))); DROP9 = {f"MBPP/{x}" for x in "143 159 452 857 838".split()}
INP = {}
for f in ("train", "dev", "test"):
    for l in open(f"{O7}/../data/{f}.jsonl"):
        r = json.loads(l); INP[r["task_id"]] = r.get("inputs")
norm = lambda x: json.dumps(json.loads(json.dumps(x), parse_int=float), sort_keys=True)
def empty9(x): return x is None or x is False or x == 0 or x == "" or x == [] or x == {} or x == -1
def feats(v): return len({norm(x) for x in v}) / len(v), sum(empty9(x) for x in v) / len(v)
def kind(v): return "yes/no" if all(isinstance(x, bool) for x in v) else "number" if all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in v) else "text" if all(isinstance(x, str) for x in v) else "other"
for m in ("orig", "short2"):
    tab = collections.defaultdict(collections.Counter); names = collections.defaultdict(list)
    for t, k, y, J, P, T, tot in rows(m):
        if m == "short2" and (t not in KEPT9 or t in DROP9) or y == "neither": continue
        c = D[m][k]; new, old = json.loads(c["new"]), json.loads(c["old"]); right, wrong = (new, old) if y == "right" else (old, new)
        (dr, er), (dw, ew) = feats(right), feats(wrong); kr = kind(right) if kind(right) == kind(wrong) else "mixed"
        tab["more different results", kr]["right" if dr > dw else "wrong" if dr < dw else "same"] += 1
        tab["fewer empty results", kr]["right" if er < ew else "wrong" if er > ew else "same"] += 1
        if y == "right":
            names["right rival: more different"].append(f"{t[5:]}{'+' if dr > dw else '-' if dr < dw else '='}"); names["right rival: fewer empty"].append(f"{t[5:]}{'+' if er < ew else '-' if er > ew else '='}")
    print("==", m)
    for k in sorted(tab): print(f"  {k[0]:24} {k[1]:8} {dict(tab[k])}")
    for k, v in names.items(): print("  ", k, " ".join(v))
