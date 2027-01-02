"""Which solved-pick prompts does V88 need? The vote with the 7B's plain completions (imports added) and the letters of every subset of W, M, MS (mean over the three models). Usage: kinds241.py. Written with Claude."""
from eval241 import *
import eval241 as E1
def jk(ks): E1.P88 = ks; w, loss, ok, kn = cvset(("7b", "q3", "q35"), form="7b"); return ks, w, loss, ok, kn
if __name__ == "__main__":
    KS = [c for n in (3, 1, 2) for c in itertools.combinations(("let_W", "many_M", "many_MS"), n)]
    with get_context("fork").Pool(7) as p: Z = p.map(jk, KS, chunksize=1)
    b = Z[0]
    for ks, w, loss, ok, kn in Z: x = [loss[k] - b[2][k] for k in loss]; T = total(ok); print(f"  {' + '.join(ks):28s} {T['orig']} + {T['style']} = {sum(T.values())} | loss {np.mean(x):+.3f} +- {np.std(x) / len(x) ** .5:.3f} | affected {len(kn)}: {' '.join(sorted((t[5:] for t in kn), key=int))} | weights {w.round(2).tolist()}")
