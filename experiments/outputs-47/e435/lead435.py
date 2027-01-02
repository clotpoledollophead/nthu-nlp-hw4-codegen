"""Look at the data (no rule is chosen here): every comparison of the labelled tasks and the practice set in which Coder-7B's eight forms with solved examples prefer the other result. Written with help from Claude."""
import json, os, sys
HL = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HL); sys.argv = ["x"]
from form435 import BE, CF, KEEPF, KF, LABF, OF, shares, signal, v101
R = {json.loads(l)["task_id"]: json.loads(l) for f in ("train", "dev", "test") for l in open(f"{OF}/../data/{f}.jsonl")}; import re
for m in ("orig", "short2"):
    now = v101(m); rows = []
    for t, a in now.items():
        if m == "short2" and t not in KEEPF: continue
        M = shares(m, t); own = M.get(KF(a), 0); top = max(M, key=M.get) if M else None; ref = KF(LABF[m][t]["ref"])
        if not M or top == KF(a): continue
        c = next((c for k, c in CF[m].items() if k.split("|")[0] == t and KF(c["new"]) == top), None); s = lambda x: None if not c or signal(c, x) is None else round(signal(c, x), 2)
        rows.append((M[top] - own, t, "RIGHT" if top == ref else "wrong" if KF(a) == ref else "both wrong", M[top], own, s("J"), s("P"), s("T"), m == "orig" and t in BE))
    print(f"\n{m}: {len(rows)} tasks prefer another result:", {x: sum(r[2] == x and not r[8] for r in rows) for x in ("RIGHT", "wrong", "both wrong")}, "without rule tasks")
    for r in sorted(rows, reverse=True): d = re.sub(r"^Write a (python )?function (to|that|which) ", "", R[r[1]]["prompt"].split("\n\nImplement")[0]) if m == "orig" else ""; print(f"  {r[1][5:]:>4}{'r' if r[8] else ' '} {r[2]:10} lead {r[0]:+.2f} ({r[3]:.2f}/{r[4]:.2f}) J {r[5]} P6 {r[6]} T {r[7]} {d[:80]}")
