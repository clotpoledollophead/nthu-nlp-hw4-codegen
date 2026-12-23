"""E207 rule (C), prepared before its result is known: where the 7B's majority and the majority of the two thinking models differ, follow the thinking models
(vetoed samples left out). Which test answers with the original wording would change, and what does it do on the validation tasks? Written with Claude."""
import csv, json
from collections import Counter
import style79 as S, try73 as T
csv.field_size_limit(10**9); KK = lambda k: T.K(json.loads(k))
F = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open("../submission-v80.csv"))}
P, PV = json.load(open("../v77/pool_test.json")), json.load(open("../v77/pool_val.json")); rew = {"MBPP/" + x.strip().split("/")[-1] for x in open("../v83/ids2.txt") if x.strip()}
def maj(e, srcs):
    L = [(k, b) for s in srcs for k, b, *_ in e.get(s, []) if k and not T.none(k)]; ok = [k for k, b in L if not b] or [k for k, b in L]; c = Counter(KK(k) for k in ok); return c.most_common(1)[0] + (sum(c.values()),) if c else (None, 0, 0)
def apply(e, now, least):
    a, n, _ = maj(e, ["c7"]); b, m, _ = maj(e, ["q3", "q35"]); return b if a and b and a != b and now == a and m >= least else now
for least in (4, 5, 6, 7, 8):
    ch = [t for t in F if t in P and S.original(S.D(S.test[t])) > 0 and t not in rew and apply(P[t], T.K(F[t]), least) != T.K(F[t])]
    now = {t: KK(T.base76(e)[0]) if T.base76(e)[0] else None for t, e in PV.items()}; ref = {t: (KK(json.dumps(e["ref"])) if e.get("ref") else None) for t, e in PV.items()}
    r0 = sum(now[t] == ref[t] for t in PV if ref[t]); r1 = sum(apply(e, now[t], least) == ref[t] for t, e in PV.items() if ref[t])
    vch = [(t[5:], "now right" if now[t] == ref[t] else "new right" if apply(e, now[t], least) == ref[t] else "both wrong") for t, e in PV.items() if ref[t] and apply(e, now[t], least) != now[t]]
    print(f"at least {least} of 8 thinking samples: test changes {[t[5:] for t in ch]} | validation {r0} -> {r1} of {sum(1 for t in PV if ref[t])}, changed {vch}")
    if least == 4:
        for t in ch: a, b = maj(P[t], ["c7"]), maj(P[t], ["q3", "q35"]); print("   ", t, " ".join(S.D(S.test[t]).split())[17:120], "\n        V80 = 7B", a[1:], str(a[0])[:110], "\n        thinking", b[1:], str(b[0])[:110])
