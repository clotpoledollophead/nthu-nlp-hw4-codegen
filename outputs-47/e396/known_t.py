"""E396: the few conflict comparisons whose slower look was already asked (the plain evidence was a single form then). Written with Claude."""
import os, sys, json; H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7); __file__ = f"{H7}/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\":")[0], "count396", "exec"), globals())
for m in ("short2", "orig", "test"):
    print(m, " ".join(f"{t[5:]}{'r' if m == 'orig' and t in BE else ''}:{y}(J{J:+.1f} P{P:+.1f} T{T:+.1f})" for t, k, y, J, P, T, tot in rows(m) if T is not None and (J > 0) != (P > 0)))
