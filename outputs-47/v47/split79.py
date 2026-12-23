"""How the three models split on the undecided tasks (test, no labels). Written with Claude."""
import json, sys
from collections import Counter
sys.path.insert(0, ".")
import try73 as T
Q = json.load(open("../v77/pool_test.json")); D = {r["task_id"]: r for r in map(json.loads, open("../../data/test.jsonl"))}
for t in sys.argv[1:]:
    t = "MBPP/" + t; e = Q[t]; print("##", t[5:], D[t]["prompt"].split("\n\nImplement")[0].replace("\n", " ")[:220], "|", D[t]["prompt"].split("def ")[-1].split("\n")[0], "|", str(D[t]["inputs"])[:170])
    for s, n in (("c7", "7B"), ("q3", "Qwen3-8B"), ("q35", "Qwen3.5-9B")):
        c = Counter(k for k, b, _ in e.get(s, []) if k); print(f"   {n:11s}", [(k[:105], v) for k, v in c.most_common(4)], "none:", sum(not k for k, b, _ in e.get(s, [])))
