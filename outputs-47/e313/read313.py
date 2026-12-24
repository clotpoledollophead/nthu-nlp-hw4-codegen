"""E313: blind reading list for the disputed short test descriptions. show FROM TO: description, header and the calls whose results differ, all results of the comparisons (the answer of step 6 and its rivals) as letters in random order,
without votes, evidence or source. The verdicts (verdicts313.json: {task: {"best": "A" or "AB", "sure": 0|1}}, "?" = cannot be decided) only compare whole methods; they never change an answer, a weight or a threshold.
count KINDS...: tasks on which each combination of evidence gives a result judged right. Written with Claude."""
import json, os, random, sys
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; ARGS = sys.argv[1:]
C = json.load(open(O / "v89nb/cache/comp_test_v.json")); rows = {r["task_id"]: r for r in map(json.loads, open(O.parent / "data/test.jsonl", encoding="utf-8-sig"))}
num = lambda v: float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else [num(x) for x in v] if isinstance(v, (list, tuple)) else {k: num(x) for k, x in v.items()} if isinstance(v, dict) else v
K = lambda o: json.dumps(num(o), sort_keys=True); G = {}
for k, c in C.items():
    if c["own"]: G.setdefault(k.split("|")[0], {}).update({K(json.loads(c["old"])): json.loads(c["old"]), K(json.loads(c["new"])): json.loads(c["new"])})
def options(t): ks = sorted(G[t]); random.Random(f"313{t}").shuffle(ks); return ks
T = sorted(G, key=lambda t: int(t[5:]))
if __name__ == "__main__" and ARGS[0] == "show":
    for t in T[int(ARGS[1]):int(ARGS[2])]:
        r = rows[t]; ks = options(t); o = [G[t][k] for k in ks]; inp = json.loads(r["inputs"]) if isinstance(r["inputs"], str) else r["inputs"]; head = r["prompt"].strip().split("\n\nImplement this Python function:\n")
        print(f"##### {t[5:]}: {' '.join(head[0].split())} || {head[1].strip() if len(head) > 1 else ''}"); n = max(map(len, o)); d = [i for i in range(n) if len({K(x[i]) if i < len(x) else "-" for x in o}) > 1]
        pick = []  # calls that tell all results apart, at least three when there are that many
        while d and (len(pick) < min(3, len(d)) or len({tuple(K(x[i]) if i < len(x) else "-" for i in pick) for x in o}) < len(o)) and len(pick) < len(d):
            pick.append(max((i for i in d if i not in pick), key=lambda i: (len({tuple(K(x[j]) if j < len(x) else "-" for j in pick + [i]) for x in o}), -i)))
        for i in sorted(pick):
            print("   ", str(inp[i]).strip()[:230]); same = {}
            for l, x in zip("ABCDEFGHIJ", o): same.setdefault(json.dumps(x[i])[:170] if i < len(x) else "-", []).append(l)
            for v, ls in same.items(): print(f"      {''.join(ls)}: {v}")
