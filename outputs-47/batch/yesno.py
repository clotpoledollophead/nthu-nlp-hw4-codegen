"""Yes/no answers: true/false or 1/0? How often do Coder-7B's new forms return 1/0 where the answer is a yes/no list, on the labelled tasks (reference known), the practice set and the test. Written with help from Claude."""
import csv, json, os, re, sys
HB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{HB}/v89nb"); csv.field_size_limit(10**9)
from score89 import V
LB = json.load(open(f"{HB}/v89nb/cache/lab89.json")); OB = json.load(open(f"{HB}/v89nb/own89.json")); KB = lambda v: V.K(json.loads(v) if isinstance(v, str) else v)
SB = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(f"{HB}/submission-v101.csv"))}
FB = [f"e426/shares_{x}" for x in ("header", "page", "middle")] + [f"e430/shares_{x}" for x in ("rand_header", "rand_page", "rand_middle", "quirk", "hundred")]; S = {f: json.load(open(f"{HB}/{f}.json")) for f in FB}
yes = lambda o: isinstance(o, list) and o and all(isinstance(x, bool) for x in o)
R = {json.loads(l)["task_id"]: json.loads(l) for f in ("train", "dev", "test") for l in open(f"{HB}/../data/{f}.jsonl")}; d = lambda t: re.sub(r"^Write a (python )?function (to|that|which) ", "", R[t]["prompt"].split("\n\nImplement")[0])[:95]
for m, A in (("orig", {t: x["ref"] for t, x in LB["orig"].items()}), ("short2", {t: x["ref"] for t, x in LB["short2"].items()}), ("test", {t: o for t, o in SB.items() if OB[t]})):
    L = []
    for t, o in A.items():
        if not yes(o): continue
        b, i = KB(o), KB([int(x) for x in o]); p = [S[f].get(f"{m}|{t}", {}) for f in FB]
        if not any(p): continue
        L.append((sum(x.get(i, 0) for x in p) / len(FB), sum(x.get(b, 0) for x in p) / len(FB), t))
    print(f"{m}: {len(L)} yes/no tasks; 1/0 more often than true/false: {sum(a > b for a, b, _ in L)}; mean share 1/0 {sum(a for a, *_ in L) / len(L):.3f}, true/false {sum(b for _, b, _ in L) / len(L):.3f}")
    for a, b, t in sorted(L, reverse=True)[:9]: print(f"    {t[5:]:>4} 1/0 {a:.2f} true/false {b:.2f} | {d(t)}")
