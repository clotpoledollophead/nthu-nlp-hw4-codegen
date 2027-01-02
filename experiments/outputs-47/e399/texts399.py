"""E399: what the judge wrote about right results that it turned down (practice set and labelled tasks); reading only. Usage: texts399.py TASK [...]. Written with Claude."""
import os, sys, json; H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7); W9 = {f"MBPP/{x}" for x in sys.argv[1:]}; __file__ = f"{O7}/e396/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\":")[0], "count396", "exec"), globals())
import glob
A9 = {}
for f in glob.glob(f"{O7}/v89nb/store/with*_rules@*.jsonl") + glob.glob(f"{O7}/v89nb/store/with*_rules.jsonl") + glob.glob(f"{O7}/v89nb/store/*_rules*.jsonl"):
    for l in open(f):
        r = json.loads(l); A9.setdefault(r["id"], r)
print(len(A9), "stored answers"); sys.path.insert(0, f"{O7}/v89nb")
