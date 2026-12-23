"""E255: share of the picks for every result (4 answers per task, order rotated) -> share255.json {"tag|task": {result key: share}}. An answer without a pick counts for nobody. Written with Claude."""
import sys; FILES = sys.argv[1:] or ["ans_test_q35.jsonl", "ans_labelled_q35.jsonl"]; sys.argv = ["x", "none"]
from contrast255 import *
S5 = {}
for p in FILES:
    for r in map(json.loads, open(H5 / p)):
        tag, t, j = r["id"].split("|"); G = groups(pool_of(tag, t)); d = S5.setdefault(f"{tag}|{t}", {})
        for x in r["texts"]:
            o = picked(x, G, int(j))
            if o is not None: d[V.K(o)] = d.get(V.K(o), 0) + 1 / 4
(H5 / "share255.json").write_text(json.dumps(S5)); print(len(S5), "tasks; all four picks alike:", sum(max(d.values(), default=0) == 1 for d in S5.values()))
