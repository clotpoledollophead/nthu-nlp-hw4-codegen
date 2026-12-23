"""Which labelled tasks have the right result only among the plain completions (not among the voted options)? Prints counts and shares per model. Usage: miss241.py. Written with Claude."""
from eval241 import *
if __name__ == "__main__":
    P_ = {s: len(Q3.POOL[s]) for s in Q3.POOL}; print("tasks per set:", P_, "| tasks with at least two options:", {s: len(C.OPT[s]) for s in C.OPT})
    for s in Q3.POOL:
        rows = []
        for t in Q3.POOL[s]:
            y = Q3.RIGHT[s][t]; q = C.OPT[s].get(t); keys = [V.K(o) for o in q["options"]] if q else None; b = base(s, t); one = max(Counter({k: sum(x.get(k, 0) for x in b.values()) for x in b.values() for k in x}).items(), key=lambda z: z[1])[0] if b else None
            inopt = y in keys if keys else y == one; sh = {m: shares(RAWS[m][s].get(t, []), max(len(RAWS[m][s].get(t, [])), 1)) for m in RAWS}
            if not inopt: rows.append((t[5:], "options" if keys else "single", {m: round(sh[m].get(y, 0), 2) for m in sh}, {m: round(sh[m].get(one, 0), 2) for m in sh} if not keys else ""))
        print(f"{s}: right result not among the options: {len(rows)}"); [print("   ", *r) for r in rows]
