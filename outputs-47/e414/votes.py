"""E414, analysis: for the tasks whose present answer is the same True or False for every call: which yes/no results with both values did the programs give,
and how many programs of each source. Written with Claude."""
import collections, json, os, sys
H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7)
__file__ = f"{O7}/e396/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\"")[0], __file__, "exec"), globals())
for m, t in (("orig", "MBPP/756"), ("short2", "MBPP/280")):
    x = L[m][t]; print(m, t, x["prompt"].split("Return values")[0][:300]); print("  reference", x["ref"], "| present", x["answer"])
    for s in ("c7", "q3first", "q3", "q35"):
        v = x[s]; print("  ", s, type(v).__name__, str(v)[:600])
    for k, c in D[m].items():
        if k.split("|")[0] == t: print("   rival", c["new"][:120], "with", c["with"], "without", c["without"], "P", c["plain"], "T", c["think"], "by", c["by"])
