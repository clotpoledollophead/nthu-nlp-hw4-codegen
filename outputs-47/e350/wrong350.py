"""E350: the comparisons of the practice exam that the judge gets wrong, for reading: sentence, header, up to three telling calls, all signals, and on request the judge's own text. miss: the other result is right, but the judge does not prefer it; false: the judge prefers a wrong other result.
Only for understanding the judge's mistakes. Usage: wrong350.py TAG miss|false [SIGNAL, JW] [FROM] [TO] [texts]; SET=style for the self-test, SET=pairs2 for the pairs with a known right result (half A only). Written with Claude."""
import json, os, re, sys
A = sys.argv[1:]; TAG, KIND = A[0], A[1]; SIG = A[2] if len(A) > 2 else "JW"; LO, HI = (int(x) for x in (A[3:5] or [0, 99])); TEXTS = "texts" in A; H = os.path.dirname(os.path.abspath(__file__)); O = f"{H}/.."; M = os.environ.get("SET", "exact2"); os.environ["TAG"] = "_n92"; sys.argv = ["x"]; sys.path[:0] = [f"{O}/v89nb", H]
from score89 import signal, L, V
from same350 import same
fl = lambda v: v; C = json.load(open(f"{O}/v89nb/cache/comp_{M}{TAG}.json")); ROWS = {r["task_id"]: r for f in ("train", "dev", "test") for r in map(json.loads, open(f"{O}/../data/{f}.jsonl", encoding="utf-8-sig"))}; ok = lambda t, a: same(a, L[M][t]["ref"]); rows = []
CLEAN = json.load(open(f"{H}/pairs350_clean.json"))[0::2] if M == "pairs2" else None  # third version of the practice set: only half A of the clean pairs is ever read, half B gives numbers only
for k, c in C.items():
    if CLEAN is not None and k.split("|")[0] not in CLEAN: continue
    t = k.split("|")[0]; new, old = json.loads(c["new"]), json.loads(c["old"]); n, o = ok(t, new), ok(t, old); j = signal(c, SIG) or 0
    if KIND == "miss" and n and not o and j <= 0.2 or KIND == "false" and o and not n and j > 0.2: rows.append((j, k, c, t, old, new))
rows.sort(key=lambda r: r[0], reverse=KIND == "false"); total = sum(ok(k.split("|")[0], json.loads(c["new"])) != ok(k.split("|")[0], json.loads(c["old"])) for k, c in C.items())
print(f"{M}{TAG}: {len(rows)} {KIND} of {total} comparisons with exactly one right result"); D = {}
if TEXTS:
    for name in ("with_rules", "without_rules"):
        p = f"{O}/v89nb/cache/dump_{name}_{M}{TAG}.jsonl"
        if os.path.exists(p): D.update({(name, r["key"]): r for r in map(json.loads, open(p))})
for j, k, c, t, old, new in rows[LO:HI]:
    x = L[M][t]; r = ROWS[t]; inp = r.get("inputs") or r.get("test_list"); d = [i for i in range(min(len(old), len(new))) if V.K([old[i]]) != V.K([new[i]])]
    print(f"\n### {k} | {SIG} {j:+.2f} W {signal(c, 'W')} P {c['plain']:+.2f} R {c['reverse']} Tr {signal(c, 'Tr')} C {c['votes']:+.2f} | rules {c['chosen']}\n  {x['prompt'].split(chr(10) * 2 + 'Implement')[0]}\n  {x['prompt'].split('function:')[-1].strip().splitlines()[0]}")
    for i in d[:3]: print("   ", re.sub(r"\s+", " ", str(inp[i]))[:200], "| right:" if ok(t, old) else "| answer:", json.dumps(old[i])[:150], "| right:" if ok(t, new) else "| other:", json.dumps(new[i])[:150])
    for order in ("old first", "new first"):
        for name in ("with_rules", "without_rules"):
            if (name, f"{k}|{order}") in D: q = D[name, f"{k}|{order}"]; print(f"  -- {name}, {order} (A = {'answer' if order == 'old first' else 'other result'}):", q["p"][0], "\n    ", q["texts"][0][-900:].replace("\n", "\n     "))
