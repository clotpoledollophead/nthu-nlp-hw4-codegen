"""E436 as a complete version (the user asked for its csv, 12-26 11:39): version 101's decision for the short descriptions with the plain evidence P = (6 x six old forms + 3 x E426 + 3 x same style) / 12. Lists what would change and which comparisons still need the slower look (step 11 asks it where J and P both speak for the rival and the sum is at least 1 : 9).
Usage: need436.py [TAG, default _bP9s]. Generative AI usage: written with help from Claude."""
import csv, json, math, os, sys
TAGN = sys.argv[1] if len(sys.argv) > 1 else "_bP9s"; HV = os.path.dirname(os.path.abspath(__file__)); OV = os.path.dirname(HV); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{OV}/v89nb"); csv.field_size_limit(10**9)
from score89 import BE, V, signal, lo, SAME
LABV = json.load(open(f"{OV}/v89nb/cache/lab89.json")); KV = lambda v: V.K(json.loads(v) if isinstance(v, str) else v); NOWV = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(f"{OV}/submission-v101.csv"))}
total = lambda p, s: (lo(p) + SAME * sum(map(lo, s))) * 3 / (1 + SAME * 2)
if __name__ == "__main__":
    for m in ("test", "orig", "short2"):
        D = json.load(open(f"{OV}/v89nb/cache/comp_{m}{TAGN}.json")); need, best, near = [], {}, []
        for k, c in D.items():
            t = k.split("|")[0]; p, j, th = signal(c, "P"), signal(c, "J"), signal(c, "T")
            if p is None or j is None or p <= 0 or j <= 0 or lo(p) + lo(j) < math.log(1 / 9): continue
            if th is None: need.append((t, k, round(j, 2), round(p, 2), c["new"][:70])); continue
            e = total(p, [j, th])
            if th > 0 and e >= math.log(3) and e > best.get(t, (-9,))[0]: best[t] = (e, c, j, p, th)
            elif m == "test": near.append((t, round(j, 2), round(p, 2), round(th, 2), round(math.exp(e), 2), c["new"][:60]))
        print(f"== {m}: {len(D)} comparisons, changed {len(best)}, slower look still missing for {len(need)}")
        for x in need: print("   needs T:", x[0], *x[2:])
        if m == "test":
            for t, (e, c, j, p, th) in sorted(best.items()):
                if KV(c["new"]) != KV(NOWV[t]): print("   DIFFERENT from version 101:", t, "J", round(j, 2), "P", round(p, 2), "T", round(th, 2), "|", c["new"][:90], "| now", json.dumps(NOWV[t])[:90])
            gone = [t for t in {k.split("|")[0] for k in D} if t not in best and any(k.split("|")[0] == t for k in D) and KV(next(c["old"] for k, c in D.items() if k.split("|")[0] == t)) != KV(NOWV[t])]; print("   changed by version 101 but not by this rule (may come from step 9b or the yes/no check):", sorted(gone, key=lambda t: int(t[5:])))
            print("   close but not changed:"); [print("     ", *x) for x in sorted(near, key=lambda x: -x[4])[:14]]
