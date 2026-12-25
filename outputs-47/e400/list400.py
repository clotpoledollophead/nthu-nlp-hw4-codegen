"""E400: the comparisons of the first stage (exactly one of the two results is right): filtered practice set without the five doubtful labels, labelled short descriptions without the rule tasks. Written with Claude."""
import os, sys, json; H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7); __file__ = f"{O7}/e396/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\":")[0], "count396", "exec"), globals())
A = {m: [k for t, k, y, *_ in rows(m) if y in ("right", "wrong") and not (m == "orig" and t in BE)] for m in ("short2", "orig")}
for m in A:  # the dumped texts belong to the same pair of results
    for tag in ("_dj",):
        C = json.load(open(f"{O7}/v89nb/cache/comp_{m}{tag}.json")); assert all(C[k]["new"] == D[m][k]["new"] and C[k]["old"] == D[m][k]["old"] for k in A[m])
json.dump(A, open(f"{H7}/ask400.json", "w")); print({m: len(v) for m, v in A.items()})
