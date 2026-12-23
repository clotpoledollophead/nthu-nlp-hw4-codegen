"""P(206 joined / 819 numbers is right and public) and tasks 415, 243 for runs of past83d.py on different sets of uploads. Written with Claude."""
import json, sys, numpy as np
for f in sys.argv[1:]:
    r = json.load(open(f"v83/past_{f}.json")); T, c = r["tasks"], r["cnt"]; g = max(1, r["good"]); out = []
    for q in ("206", "819", "415", "243", "391"):
        if "MBPP/" + q in T: x = c[T.index("MBPP/" + q)]; out.append(f"{q}: V80's right & public {x[1] / g:.2f}, other right & public {sum(x[2:]) / g:.2f}")
    print(f, r["good"], "samples |", " | ".join(out))
