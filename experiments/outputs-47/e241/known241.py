"""Affected test tasks: share of V85's answer (proxy) and of the strongest other result in every source. Usage: known241.py. Written with Claude."""
from eval241 import *
if __name__ == "__main__":
    cols = {**{f"plain {m}": lambda t, m=m: shares(RAWS[m]["known"].get(t, []), max(len(RAWS[m]["known"].get(t, [])), 1)) for m in RAWS}, "chat 7b": lambda t: list(base("known", t).values())[0], "q3": lambda t: list(base("known", t).values())[1], "q35": lambda t: list(base("known", t).values())[3], "chat seed": lambda t: CHAT.get(("known", t), {})}
    print("task  " + "  ".join(f"{c:>13s}" for c in cols) + "   letters MS q35/q3/7b (0 = best option)")
    for t in sorted(Q3.POOL["known"], key=lambda t: int(t[5:])):
        y = Q3.RIGHT["known"][t]; out = []
        for c, f in cols.items(): d = f(t); oth = max((v for k, v in d.items() if k != y), default=0); out.append(f"{d.get(y, 0):.2f} / {oth:.2f}")
        L_ = [LET[m]["many_MS"].get(("known", t), {}) for m in ("q35", "q3", "7b")]; print(f"{t[5:]:>4s}  " + "  ".join(f"{x:>13s}" for x in out) + "   " + " ".join(f"{d.get(y, -9) - max(d.values()):.1f}" if d else "-" for d in L_))
