"""Do several models agree against the present answer after they saw solved tasks? Sources: 7B forms (E426), quick chat programs of the three models (E424). For every task: the results other than the present answer that get at least half of a source's programs, and by how many models.
Generative AI usage: written with help from Claude."""
import csv, json, os, sys
HA = os.path.dirname(os.path.abspath(__file__)); OA = os.path.dirname(HA); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{OA}/v89nb"); csv.field_size_limit(10**9)
from score89 import BE, V, signal
LABA = json.load(open(f"{OA}/v89nb/cache/lab89.json")); OWNA = json.load(open(f"{OA}/v89nb/own89.json")); KEEPA = set(json.load(open(f"{OA}/e308/kept308_form.json"))) - {f"MBPP/{x}" for x in "143 159 452 857 838".split()}; KA = lambda v: V.K(json.loads(v) if isinstance(v, str) else v)
F = [json.load(open(f"{OA}/e426/shares_{f}.json")) for f in ("header", "page", "middle")]; Q = {m: json.load(open(f"{OA}/e424/shares_quick_{m}.json")) for m in ("7b", "q35", "q3")}
SUBA = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(f"{OA}/submission-v101.csv"))}
def mean(L):
    M = {}
    for s in L:
        for r, x in s.items(): M[r] = M.get(r, 0) + x / len(L)
    return M
for m, tag in (("orig", "_v101"), ("short2", "_ek"), ("test", "_v101")):
    CA = json.load(open(f"{OA}/v89nb/cache/comp_{m}{tag}.json")); tasks = [t for t in (LABA[m] if m != "test" else OWNA) if m == "orig" or m == "short2" and t in KEEPA or m == "test" and OWNA[t]]; T = {}
    for t in sorted(tasks, key=lambda t: int(t[5:])):
        a = SUBA[t] if m == "test" else LABA[m][t]["answer"]; now = KA(a) if a else None; ref = None if m == "test" else KA(LABA[m][t]["ref"]); i = f"{m}|{t}"
        src = {"7B": mean([mean([s.get(i, {}) for s in F]), Q["7b"].get(i, {})]), "q35": Q["q35"].get(i, {}), "q3": Q["q3"].get(i, {})}
        B = {r for s in src.values() for r in s if r != now}
        for b in B:
            who = [n for n, s in src.items() if s.get(b, 0) >= 0.5]
            if len(who) >= 1:
                c = next((c for k, c in CA.items() if k.split("|")[0] == t and KA(c["new"]) == b), None); kind = "?" if ref is None else "RIGHT" if b == ref else "loses" if now == ref else "neither"
                T.setdefault(len(who), []).append((kind, t[5:] + ("r" if m == "orig" and t in BE else ""), "+".join(who), None if c is None else (round(signal(c, "P") or 0, 2), round(signal(c, "J") or 0, 2), signal(c, "T")), b[:50], (now or "")[:50]))
    print("==", m)
    for n in sorted(T, reverse=True):
        x = [r[0] for r in T[n]]; print(f"  {n} model(s) prefer another result: {len(x)} | right {x.count('RIGHT')}, loses {x.count('loses')}, neither {x.count('neither')}")
        for r in (T[n] if n >= 2 else [r for r in T[n] if r[0] in ("RIGHT", "?")]): print("      ", *r)
