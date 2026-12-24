"""E350, third version: scores judge texts on the pairs with a known right result (pairs350.py). For every tag and kind of evidence: on how many pairs it points to the result of the program for which the sentence was written, and the separation (which of the two results plays
the present answer was drawn at random). Further tags are compared with the first one pair by pair. Main set: the clean pairs, where my blind reading of the sentence agrees with the program. half=A / half=B: only every other clean pair (A may be read to improve a text, B only
gives numbers). Usage: pairscore350.py TAG[:SIGNAL] [TAG[:SIGNAL] ...] [half=A|half=B] [list]    default signal: J. Written with Claude."""
import json, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[1:]; HALF = next((a[5:] for a in A if a.startswith("half=")), ""); SPEC = [tuple((a + ":J").split(":")[:2]) for a in A if a.startswith("_")]
os.environ["TAG"] = "_n92"; sys.argv = ["x"]; sys.path[:0] = [f"{H}/../v89nb", H]
import score89 as Q; from score89 import signal, total; from same350 import same
P = json.load(open(f"{H}/pairs350.json")); CLEAN = json.load(open(f"{H}/pairs350_clean.json")); CLEAN = CLEAN[0::2] if HALF == "A" else CLEAN[1::2] if HALF == "B" else CLEAN
def values(tag, kind):
    """{task: (evidence for the right result, does it play the new one)}; None = no evidence of this kind."""
    out = {}
    for k, c in json.load(open(f"{H}/../v89nb/cache/comp_pairs2{tag}.json")).items():
        t = k.split("|")[0]; a, b = same(json.loads(c["new"]), P[t]["right"]), same(json.loads(c["old"]), P[t]["right"])
        if a == b or not same(json.loads(c["old"] if a else c["new"]), P[t]["other"]): continue  # only the given pair
        s = total(c, kind.split("+")) if "+" in kind else signal(c, kind)
        if s is not None: out[t] = (s if a else -s, a)
    return out
def auc(V):
    a, b = [s for s, n in V if n], [-s for s, n in V if not n]; return sum((x > y) + (x == y) / 2 for x in a for y in b) / max(1, len(a) * len(b))
def line(V, T): v = [V[t] for t in T if t in V]; r = sum((s > 0) + (s == 0) / 2 for s, _ in v); return f"{r:5.1f} of {len(v)} right, separation {auc(v):.3f}, weak (below log 2) {sum(abs(s) < np.log(2) for s, _ in v)}"
ALL = {s: values(*s) for s in SPEC}; base = SPEC[0]
for s in SPEC:
    print(f"{s[0]:6} {s[1]:8} clean{' half ' + HALF if HALF else ''}: {line(ALL[s], CLEAN)}" + ("" if HALF else f" | all: {line(ALL[s], P)}"))
    if s == base: continue
    T = [t for t in CLEAN if t in ALL[s] and t in ALL[base]]; up = [t for t in T if ALL[s][t][0] > 0 >= ALL[base][t][0]]; down = [t for t in T if ALL[s][t][0] <= 0 < ALL[base][t][0]]; rng = np.random.RandomState(0); D = []
    for _ in range(1000): u = [T[i] for i in rng.randint(0, len(T), len(T))]; D.append(auc([ALL[s][t] for t in u]) - auc([ALL[base][t] for t in u]))
    print(f"       against {base[0]} {base[1]}: better {len(up)}, worse {len(down)}, net {len(up) - len(down):+d}; separation {auc([ALL[s][t] for t in T]) - auc([ALL[base][t] for t in T]):+.3f} [{np.percentile(D, 2.5):+.3f}, {np.percentile(D, 97.5):+.3f}]" + (f"\n       better {' '.join(t[5:] for t in up)} | worse {' '.join(t[5:] for t in down)}" if HALF != "B" else ""))
if "list" in A and HALF != "B":
    for s in SPEC: print(s[0], s[1], "wrong on clean pairs:", " ".join(f"{t[5:]}({ALL[s][t][0]:+.1f})" for t in CLEAN if t in ALL[s] and ALL[s][t][0] <= 0))
