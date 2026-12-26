"""For version 101's errors on the labelled tasks (and its practice errors): is the right result among the results of any program or completion that we have (so it could be chosen), or did no program return it? Only used to decide which kind of method can still help. Written with help from Claude."""
import csv, glob, json, os, sys
HM = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HM); sys.argv = ["x"]
from form435 import BE, CF, KEEPF, KF, LABF, SF, OF, shares, signal, v101
six = {m: json.load(open(f"{OF}/v89nb/cache/comp_{m}_n1.json")) for m in ("orig", "short2")}
for m in ("orig", "short2"):
    now = v101(m); rows = []; n = [0, 0, 0]
    for t, a in now.items():
        if m == "short2" and t not in KEEPF: continue
        ref = KF(LABF[m][t]["ref"])
        if KF(a) == ref: continue
        c = next((c for k, c in six[m].items() if k.split("|")[0] == t and KF(c["new"]) == ref), None); s = shares(m, t).get(ref, 0)
        i = 0 if c else 1 if s > 0 else 2; n[i] += 1
        rows.append(f"  {t[5:]:>4}{'r' if m == 'orig' and t in BE else ' '} {('compared', 'only in completions', 'no program')[i]:20} new forms {s:.2f} " + (" ".join(f"{x} {signal(c, x):+.2f}" for x in "JPTRC" if signal(c, x) is not None) if c else ""))
    print(f"{m}: {len(rows)} errors; right result compared {n[0]}, only among the new completions {n[1]}, returned by no program {n[2]}"); print("\n".join(sorted(rows, key=lambda x: x[7:28])))
