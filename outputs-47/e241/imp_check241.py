"""E241c: V88's vote with the 7B's plain completions as they are and with missing standard imports added; loss difference, changed tasks, and how often the import version reaches its total when its plain
column is shuffled between the options. Usage: imp_check241.py. Written with Claude."""
from eval241 import *
full = ("7b", "q3", "q35")
def run2(a):
    imp, seed = a; RAWS["7b"] = F.fixed("7b") if imp else Q3.outputs("7b"); w, loss, ok, kn = cvset(full, None if seed is None else random.Random(seed), ("7b", "let") if seed is not None and seed >= 1000 else (), "7b"); return imp, seed, w, loss, ok, kn
def shuf(seed):
    """Plain column and letters shuffled, the votes stay."""
    RAWS["7b"] = F.fixed("7b"); rnd = random.Random(seed); X = {s: {t: L_ for t, L_ in RAWS["7b"][s].items()} for s in RAWS["7b"]}
    return sum(total(cvset(full, rnd, ("plain7b", "let"), "7b")[2]).values())
if __name__ == "__main__":
    A, B_ = run2((False, None)), run2((True, None))
    for n, r in (("as they are", A), ("imports added", B_)): T = total(r[4]); print(f"  {n:14s} {T['orig']} + {T['style']} = {sum(T.values())} | loss {np.mean(list(r[3].values())):.3f} | affected {len(r[5])} | weights {r[2].round(2).tolist()}")
    d = [B_[3][k] - A[3][k] for k in A[3]]; print(f"  loss difference {np.mean(d):+.3f} +- {np.std(d) / len(d) ** .5:.3f} | gained {[(k[0], k[1][5:]) for k in A[4] if B_[4][k] and not A[4][k]]} lost {[(k[0], k[1][5:]) for k in A[4] if A[4][k] and not B_[4][k]]}")
