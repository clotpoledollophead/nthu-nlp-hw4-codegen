"""E255: the results that contrast255.py shows, in their true Python form: {set|task: {call number: {result: repr}}} for the calls that are shown. No label is used. Writes typed255.json. Written with Claude."""
import os, sys; os.environ["CUDA_VISIBLE_DEVICES"] = ""; sys.path[:0] = ["../e258"]; import gather258 as G258; sys.argv = [sys.argv[0], "none"]
from contrast255 import *
need = list(every()); B = G258.gather(set(need)); jobs, lost = [], Counter()
for tag, t in need:
    R5 = groups(pool_of(tag, t)); ids = shown_ids(row_of(tag, t), R5)
    for o in R5:
        c = B[tag, t].get(V.K(o)); lost[tag] += c is None
        if c: jobs += [(tag, t, i, V.K(o), c) for i in ids]
def run5(j):
    try: return G258.typed(row_of(j[0], j[1]), j[4], j[2])
    except Exception: return None
outs = list(g["sandbox_pool"].map(run5, jobs)); T5 = {}
for (tag, t, i, k, _), o in zip(jobs, outs):
    if o is not None: T5.setdefault(f"{tag}|{t}", {}).setdefault(str(i), {})[k] = o
json.dump(T5, open(H5 / "typed255.json", "w")); print(len(need), "tasks,", len(jobs), "calls; results without a program", dict(lost), "| no result again", sum(o is None for o in outs))
