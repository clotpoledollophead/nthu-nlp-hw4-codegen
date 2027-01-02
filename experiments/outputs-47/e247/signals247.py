"""E247: every cheap signal of E229/E231/E232 (letters after solved picks, reversed question "how likely is this description for this program / these results") by wording group: on how many tasks is the right option
ranked first? Known = the affected test tasks (V85's answer as a proxy), split into own wording and rewritten; labelled: orig and style. Usage: signals247.py. Written with Claude."""
import os, sys; sys.argv = sys.argv[:1]; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../e241")); sys.path.insert(0, os.getcwd())
from eval241 import *
if __name__ == "__main__":
    SP = json.load(open("../e247/split247.json")); grp = lambda s, t: s if s != "known" else "own" if SP["test"][t] >= SP["cut"] else "rewritten"; print("signals:", {k: len(P[k]) for k in P}); rows = []
    for k in P:
        for i, m in enumerate(("q35", "q3", "7b")[:len(P[k])]):
            D_ = P[k][i]; c, n, hit = Counter(), Counter(), []
            for (s, t), d in D_.items():
                keys = [V.K(o) for o in C.OPT[s][t]["options"]] if t in C.OPT.get(s, {}) else None
                if not keys or C.RIGHT[s][t] not in keys or not d: continue
                g_ = grp(s, t); n[g_] += 1; ok = max(d, key=d.get) == C.RIGHT[s][t]; c[g_] += ok
                if ok and g_ in ("own", "rewritten"): hit.append(t[5:])
            rows.append((c["rewritten"], f"{k:12s} {m:4s} " + " | ".join(f"{x} {c[x]:2d}/{n[x]:2d}" for x in ("orig", "style", "own", "rewritten")) + " | " + " ".join(hit)))
    for _, r in sorted(rows, key=lambda x: -x[0]): print(r)
