"""E393: the strongest rivals of the test's short descriptions by the sums of evidence (J T + half [+ C], J EP + half + C), to see what a looser second file would change. Written with Claude."""
import os, sys; HT = os.path.dirname(os.path.abspath(__file__)); sys.argv = ["auc393.py"]; exec(compile(open(f"{HT}/auc393.py").read().replace("os.path.abspath(__file__)", repr(f"{HT}/auc393.py")).split("print(\" \" * 22")[0], "auc393", "exec"), globals())
rows_ = {r["task_id"]: r for r in map(json.loads, open(f"{HT}/../../data/test.jsonl", encoding="utf-8-sig"))}; R_ = []
for k, c in D["test"].items():
    s = {x: signal(c, x) for x in ("J", "T", "EP", "C")}; s["half"] = plain(c, "test", k, .5, "own"); s["six"] = plain(c, "test", k, 1 / 6, "own")
    if s["J"] is None or s["half"] is None: continue
    kinds = 1 + (s["T"] is not None); a = (total(s, ("J", "T"), "half")) * (1 + kinds) / (1 + SAME * kinds); b = total(s, ("J", "EP"), "half") * 3 / (1 + 2 * SAME); R_.append((a + b, a, b, k, c, s))
R_.sort(key=lambda x: -x[0]); seen = set()
for tot, a, b, k, c, s in R_[:40]:
    t = k.split("|")[0]
    if t in seen: continue
    seen.add(t); show_ = lambda x: json.dumps(json.loads(x))[:105]
    print(f"{t[5:]:>4} J+T+P {a:+.2f} J+EP+P {b:+.2f} | J {s['J']:+.2f} T {s['T'] if s['T'] is None else round(s['T'], 2)} EP {s['EP'] if s['EP'] is None else round(s['EP'], 2)} few {signal(c, 'P'):+.2f} six {s['six']:+.2f} C {s['C']:+.2f} | {rows_[t]['prompt'].split(chr(10) + chr(10) + 'Implement')[0][:100]}"); print("        now", show_(c["old"]), "| other", show_(c["new"]))
