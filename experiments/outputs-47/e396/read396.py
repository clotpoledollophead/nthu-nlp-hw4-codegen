"""E396: prints the conflict comparisons in which the other result is right (practice set and labelled tasks): sentence, header, the calls that tell the two results apart, all quick signals. For reading only. Written with Claude."""
import os, sys, json; H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7); W9 = sys.argv[1] if len(sys.argv) > 1 else "right"; __file__ = f"{H7}/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\":")[0], "count396", "exec"), globals())
for m in ("short2", "orig"):
    for t, k, y, J, P, T, tot in rows(m):
        if y != W9 or (J > 0) == (P > 0) or lo(J) + lo(P) < math.log(1 / 9) - 1e-9 or (m == "orig" and t in BE): continue
        c = D[m][k]; print(f"## {t} {m} J{J:+.2f} P{P:+.2f} EP{c.get('shots') if c.get('shots') is None else round(c['shots'], 2)} rules {c['chosen']} | {L[m][t]['prompt'][:330]!r}"); a, b = json.loads(c["old"]), json.loads(c["new"]); print("   now  :", json.dumps([x for x, z in zip(a, b) if x != z][:3])[:230]); print("   other:", json.dumps([z for x, z in zip(a, b) if x != z][:3])[:230])
