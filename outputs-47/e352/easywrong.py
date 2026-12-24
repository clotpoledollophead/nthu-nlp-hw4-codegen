"""Where the comparison on easier calls (JE) and the usual one (J) disagree about which side is right, for comparisons with exactly one right result: the sentence, the easy calls with both results, both signals and the last words of one judge answer."""
import json, os, sys
MODES = sys.argv[1].split(","); os.environ["TAG"] = "_n92e"; sys.argv = ["x"]; O = "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47"; sys.path.insert(0, f"{O}/v89nb"); from score89 import *
IN = {}; [IN.update({r["id"]: r for r in map(json.loads, open(f"{O}/e352/judge_in_{m}_facts.jsonl"))}) for m in MODES]; OUT = {r["id"]: r for r in map(json.loads, open(f"{O}/e352/judge_out_facts.jsonl"))}
tot = {}
for m in MODES:
    own = json.load(open(f"{O}/v89nb/cache/comp_{m}_e352f.json")); key = {(k.split("|")[0], c["new"], c["old"]): k for k, c in own.items()}; T = {r["task_id"]: r for f in ("train", "dev", "test") for r in map(json.loads, open(f"{O}/../data/{f}.jsonl"))}
    for k, c in C[m].items():
        t = k.split("|")[0]
        if c.get("easy") is None: continue
        if m == "test":
            if c["own"] or t not in READ: continue
            a, b = c["new"] in OK[t], c["old"] in OK[t]
        else: r = V.K(L[m][t]["ref"]); a, b = c["new"] == r, c["old"] == r
        if a == b: continue
        j, e = signal(c, "J"), c["easy"]; sj, se = (j > 0) == a, (e > 0) == a; tot[m, sj, se] = tot.get((m, sj, se), 0) + 1
        if sj != se:
            i = f"{m}|{key[t, c['new'], c['old']]}|old first"; p = IN[i]["messages"][0]["content"]; x = p[p.index("for example:") + 12:].split("\n\nAbout this")[0].split("\n\nHow such")[0].strip()
            print(f"\n### {m} {t[5:]} J {j:+.2f} JE {e:+.2f} | right: {'B (new)' if a else 'A (present answer)'} | {'JE wrong' if sj else 'JE right'}\n  {p.split(chr(10))[0][:300]}\n  {x[:520]}\n  judge: ...{OUT[i]['texts'][0][-420:].replace(chr(10), ' ')}")
print("\n(set, J right, JE right): count", tot)
