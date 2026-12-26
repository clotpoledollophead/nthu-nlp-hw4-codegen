"""E430, rule M2 (EXPERIMENTS.md, 12-26 08:08, written before four of its five forms had results): only the forms that show random solved tasks (rand_header, rand_page, rand_middle, quirk, hundred), mean of the shares. If their most frequent result is not
version 101's answer, leads by at least 0.5 and the comparison is not against it (J > -0.5), it takes the answer's place. One rule for all short descriptions. Passes for the main file: labelled (without rule tasks) + practice right >= 3 x wrong and 0.31 x right - wrong > 0;
second file only: right >= 2 x wrong, and the changed test answers read anonymously are not more often clearly worse than clearly better. 411 and 490 are not scored on the practice set (their labels are open questions).
Usage: m2_430.py [test]. Generative AI usage: written with help from Claude."""
import csv, json, math, os, sys
SHOW = "test" in sys.argv; HM = os.path.dirname(os.path.abspath(__file__)); OM = os.path.dirname(HM); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{OM}/v89nb"); csv.field_size_limit(10**9)
from score89 import BE, V, signal, total
FORMS = ("rand_header", "rand_page", "rand_middle", "quirk", "hundred"); gone = [f for f in FORMS if not os.path.exists(f"{OM}/e430/shares_{f}.json")]
if gone: sys.exit("waiting for " + " ".join(gone))
SM = [json.load(open(f"{OM}/e430/shares_{f}.json")) for f in FORMS]; LABM = json.load(open(f"{OM}/v89nb/cache/lab89.json")); OWNM = json.load(open(f"{OM}/v89nb/own89.json")); KEEPM = set(json.load(open(f"{OM}/e308/kept308_form.json"))) - {f"MBPP/{x}" for x in "143 159 452 857 838 411 490".split()}
KM = lambda v: V.K(json.loads(v) if isinstance(v, str) else v); SUBM = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(f"{OM}/submission-v101.csv"))}
CM = {m: json.load(open(f"{OM}/v89nb/cache/comp_{m}_n1.json")) for m in ("orig", "short2", "test")}
def v101(m):
    A = {t: KU for t, x in LABM[m].items() if (KU := KM(x["answer"]) if x["answer"] else None) or True}; best = {}
    for k, c in CM[m].items():
        t = k.split("|")[0]; s = [v for v in (signal(c, x) for x in "JPT") if v is not None]
        if signal(c, "J") is None or min(s) <= 0: continue
        e = total(c, "JPTG")
        if e >= math.log(3) and e > best.get(t, (0,))[0]: best[t] = (e, KM(c["new"]))
    return {**A, **{t: x for t, (_, x) in best.items()}}
def changes(m, now):
    out = {}
    for t, a in now.items():
        S = {}
        for s in SM:
            for r, x in s.get(f"{m}|{t}", {}).items(): S[r] = S.get(r, 0) + x / len(SM)
        if not S or a is None: continue
        top = max(S, key=S.get); lead = S[top] - S.get(a, 0); c = next((c for k, c in CM[m].items() if k.split("|")[0] == t and KM(c["new"]) == top), None); j = signal(c, "J") if c else None
        if top != a and lead >= 0.5 and j is not None and j > -0.5: out[t] = (lead, j, c)
    return out
T = [0, 0, 0]
for m in ("orig", "short2"):
    now = {t: a for t, a in v101(m).items() if (m == "short2" and t in KEEPM) or (m == "orig" and t not in BE)}
    for t, (lead, j, c) in changes(m, now).items():
        r = KM(LABM[m][t]["ref"]); n = KM(c["new"]); i = 0 if n == r else 1 if now[t] == r else 2; T[i] += 1; print(m, t[5:], ("RIGHT", "WRONG", "neither")[i], f"lead {lead:+.2f} J {j:+.2f}", c["show"][:1])
print(f"rule M2: right {T[0]}, wrong {T[1]}, neither {T[2]} ->", "PASSED for the main file" if T[0] >= 3 * T[1] and .31 * T[0] - T[1] > 0 else "possible for the second file" if T[0] >= 2 * T[1] and T[0] else "failed")
if SHOW:
    for t, (lead, j, c) in changes("test", {t: KM(o) for t, o in SUBM.items() if OWNM[t]}).items(): print("test", t, f"lead {lead:+.2f} J {j:+.2f}", json.dumps(SUBM[t])[:100], "->", json.dumps(c["outputs"])[:100])
