"""Compares versions of the comparisons with a base version on the four sets used so far: reading list (170 test tasks, my blind reading), the 24 affected tasks (version 85's answers), the labelled tasks with exact sentences (style) and with their own ones (orig).
Prints the right and wrong changes of every set, the sums for the rules in EXPERIMENTS.md (E361 to E363, candidate for version 93), the test answers that differ from version 92, and how the judge decided the 54 results that only the neutral names give (read93/names_truth.json).
Usage: eval93.py BASE_TAG TAG [TAG ...] [kinds="J P R T U G"]. Written with Claude."""
import json, os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[1:]; KINDS = next((a[6:] for a in A if a.startswith("kinds=")), "J P R T U G"); TAGS = [a for a in A if a.startswith("_")]
if "--dump" in A:
    os.environ["TAG"] = TAGS[0]; sys.argv = ["x"]; sys.path.insert(0, f"{H}/../v89nb"); from score89 import *
    K = KINDS.split(); T, best = answers("test", K); v92 = read(f"{O8}/submission-v92.csv"); own = json.load(open(f"{O8}/v89nb/own89.json")); final = {t: T.get(t, old[t]) for t in old}; num = lambda s: sorted(s, key=lambda t: int(t[5:]))
    R = {"reading": sorted(t for t in READ if V.K(final[t]) in OK[t]), "24": sorted(t for t in KN if V.K(final[t]) == V.K(V.V85[t]))}
    for m in ("style", "orig"):
        if m in C: R[m] = sorted(labelled(m, K)[1])
    R["changed"] = {t: [V.K(final[t]), "short" if own[t] else "exact", round(best[t][0], 2) if t in best else None] for t in num(t for t in old if V.K(final[t]) != V.K(v92[t]))}; R["all"] = {t: V.K(x) for t, x in final.items()}
    truth = json.load(open(f"{H}/read93/names_truth.json")); N = {}
    for i, x in truth.items():
        t = "MBPP/" + i.split(".")[0]; c = next((c for k, c in C["test"].items() if k.split("|")[0] == t and V.K(json.loads(c["new"])) == V.K(json.loads(x["new"]))), None)
        if c: N[i] = [x["fits"], signal(c, "J"), signal(c, "T"), round(total(c, [k for k in K if k != "U"]), 2)]
    R["names"] = N; R["sep"] = {k: [round(separation(k)[0], 3), *separation(k)[1:]] for k in ("J", "T")}; print("@@" + json.dumps(R)); raise SystemExit
def dump(tag): o = subprocess.run([sys.executable, "-W", "ignore", __file__, tag, f"kinds={KINDS}", "--dump"], capture_output=True, text=True); assert o.returncode == 0, o.stderr[-1500:]; return json.loads(o.stdout.split("@@")[1])
D = {t: dump(t) for t in TAGS}; b = D[TAGS[0]]; s = lambda x: " ".join(sorted((t[5:] for t in x), key=int)) or "-"
for tag in TAGS:
    d = D[tag]; good = bad = 0; print(f"== {tag}: J {d['sep']['J']}, T {d['sep']['T']}")
    for m in ("reading", "24", "style", "orig"):
        if m not in d or m not in b: continue
        x, y = set(b[m]), set(d[m]); print(f"   {m:8} {len(x)} -> {len(y)}  (+ {s(y - x)} | - {s(x - y)})")
        if m == "24": y24, x24 = {t for t in y - x if t not in set(d['reading']) - set(b['reading'])}, {t for t in x - y if t not in set(b['reading']) - set(d['reading'])}; good += len(y24); bad += len(x24)
        else: good += len(y - x); bad += len(x - y)
    if tag != TAGS[0]: ch = {t for t in d["all"] if d["all"][t] != b["all"][t]}; print(f"   together (every task once per set): right {good}, wrong {bad} | test answers that differ from {TAGS[0]}: {s(ch)}")
    print("   different from version 92:", " | ".join(f"{t[5:]} {k} ({o}) {v[:70]}" for t, (v, k, o) in d["changed"].items()) or "-")
    if d["names"]: n = d["names"].values(); print("   results of the neutral names:", len(d["names"]), "| sum >= 3 : 1 for", {i: x for i, x in d["names"].items() if x[3] >= 1.0986}, "| fitting ones:", {i: x for i, x in d["names"].items() if x[0] == "new"}, "| J > 0 but the old one fits:", {i: x for i, x in d["names"].items() if x[0] == "old" and (x[1] or 0) > 0})
