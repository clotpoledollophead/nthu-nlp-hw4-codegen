"""E399: the comparisons asked in the first stage: all of the filtered practice set (without the five doubtful labels) and of the labelled tasks. Written with Claude."""
import os, sys, json; H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7); __file__ = f"{O7}/e396/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\":")[0], "count396", "exec"), globals())
A = {m: [[k.split("|")[0], c["new"]] for k, c in D[m].items()] for m in ("short2", "orig")}; json.dump(A, open(f"{H7}/ask399.json", "w")); print({m: len(v) for m, v in A.items()})
