"""E393: how often the other result is right when both families of plain completions prefer it (few = with solved examples, zero = the five forms without), whatever the judge says. Written with Claude."""
import os, sys; HT = os.path.dirname(os.path.abspath(__file__)); sys.argv = ["auc393.py"]; exec(compile(open(f"{HT}/auc393.py").read().replace("os.path.abspath(__file__)", repr(f"{HT}/auc393.py")).split("ROWSX = []")[0], "auc393", "exec"), globals())
def rows(m):
    for k, c in D[m].items():
        t = k.split("|")[0]; f, z = signal(c, "P"), plain(c, m, k, 0, "own")
        if f is None or z is None: continue
        y = None
        if m != "test": ref = V.K(L[m][t]["ref"]); a, b = V.K(json.loads(c["new"])) == ref, V.K(json.loads(c["old"])) == ref; y = 1 if a else -1 if b else 0
        yield t, y, f, z, signal(c, "J"), signal(c, "EP"), signal(c, "C")
for lo_f, lo_z in ((.2, .2), (.3, .3), (.5, .2), (.5, .3), (.6, .3), (.4, .4), (.5, .5)):
    out = []
    for m in ("short2", "orig", "test"):
        X = [r for r in rows(m) if r[2] >= lo_f and r[3] >= lo_z]; word = lambda r: ("" if r[1] is None else "+" if r[1] > 0 else "-" if r[1] < 0 else "o") + r[0][5:] + ("r" if m == "orig" and r[0] in BE else "") + (f"({r[4]:+.1f})" if r[4] is not None else ""); out.append(f"{m}: " + " ".join(word(r) for r in sorted(X, key=lambda r: (-(r[1] or 0), int(r[0][5:])))))
    print(f"few >= {lo_f}, zero >= {lo_z} | " + " | ".join(out))
