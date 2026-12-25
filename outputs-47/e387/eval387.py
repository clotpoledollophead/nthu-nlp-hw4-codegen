"""E387: final answers of a version (its own runs with collect89.py) against a base version on the reading list, the 24 tasks, the exact and the original sentences of the labelled tasks; lists every comparison of the second round. Usage: eval387.py BASE_TAG TAG. No GPU. Written with Claude."""
import json, os, re, sys
O = "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47"; B, T = sys.argv[1:3]; os.environ["TAG"] = "_v95"; sys.argv = ["x"]; sys.path.insert(0, f"{O}/v89nb")
from score89 import *
s = lambda x: " ".join(sorted((t[5:] for t in x), key=int)) or "-"; F = {t: read(f"{O}/v89nb/tmp89_test{t}/submission.csv") for t in (B, T)}
for name, ok in (("reading list", {t: [t2 for t2 in READ if V.K(F[t][t2]) in OK[t2]] for t in F}), ("24 tasks", {t: [t2 for t2 in KN if V.K(F[t][t2]) == V.K(V.V85[t2])] for t in F})):
    a, b = set(ok[B]), set(ok[T]); print(f"{name:12} {len(a)} -> {len(b)}  (+ {s(b - a)} | - {s(a - b)})")
for m in ("style", "orig"):
    r = {}
    for t in (B, T):
        l = re.findall(rf"(?m)^{m}: V87 (\d+) -> (\d+) of 128 \| better ([\d ]*)\| worse ?([\d ]*)$", open(f"{O}/v89nb/cache/log{t}_{m}.log").read())[-1]; r[t] = (int(l[1]), {"MBPP/" + x for x in l[2].split()}, {"MBPP/" + x for x in l[3].split()})
    (n0, b0, w0), (n1, b1, w1) = r[B], r[T]; print(f"{m:12} {n0} -> {n1}  (+ {s((b1 - b0) | (w0 - w1))} | - {s((b0 - b1) | (w1 - w0))})")
print("test answers that differ:", s(t for t in F[B] if V.K(F[B][t]) != V.K(F[T][t])))
for m in ("test", "style", "orig"):
    p = f"{O}/v89nb/cache/round2_{m}{T}.json"
    for k, c in sorted((json.load(open(p)) if os.path.exists(p) else {}).items(), key=lambda x: -x[1]["sum"]):
        if c["sum"] > -1.5 or c["won"]: print(m, k, "| sum", round(c["sum"], 2), "WON" if c["won"] else "" if c["possible"] else "(not every kind agrees)", "| signals", [round(x, 2) for x in c["signals"]], "|", c["present"][:60], "vs", c["new"][:60])
