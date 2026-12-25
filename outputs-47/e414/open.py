"""E414, reading only: the open comparisons of short test descriptions (plain completions for the other result), with the rules the judge got. Written with Claude."""
import json, os, re
O7 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC9 = open(f"{O7}/v100nb/nb100_src.py").read(); P9 = SRC9[SRC9.index("RULES = ["):]; P9 = P9[:P9.index("\n]\n") + 3]; S9 = {}; exec(P9, S9); R9 = S9["RULES"]
rows9 = {}
for line in open(f"{O7}/../data/test.jsonl") if os.path.exists(f"{O7}/../data/test.jsonl") else []:
    r = json.loads(line); rows9[r["task_id"]] = r
C = json.load(open(f"{O7}/v89nb/cache/comp_test_v100.json"))
mean = lambda v: sum(v) / len(v) if v else None
for k, c in C.items():
    t = k.split("|")[0]
    if not c["own"] or (c["plain"] or 0) <= 0: continue
    th = [x for v in c["think"].values() for x in v]
    w = c["with"] if c["with"] is not None else c["without"]
    text = rows9.get(t, {}).get("prompt", ""); s = re.findall(r'"""(.*?)"""', text, re.S)
    print(f"{t[5:]:4} J {w:+.2f} P {c['plain']:+.2f} T {mean(th) if th else float('nan'):+.2f} | {', '.join(R9[i][0] for i in c['chosen'] or [])} | {(s[0] if s else text)[:150].strip()!r}")
    for a, b in (c["show"] or [])[:2]: print(f"        now {a[:70]}   other {b[:70]}")
