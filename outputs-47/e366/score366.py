"""E366: puts the completed answers of the slower look into the comparisons of a version. Vote of a completed answer: P(other result) - P(answer of step 6). Writes comp_*TAG + "l" (l = last line) and "0" (without a choice = 0, E365), and prints how often the completed answers point to the right result on comparisons
with exactly one right result (reading list, labelled exact and short tasks), next to the answers that named a result themselves. Usage: score366.py COMP_TAG DUMP_TAG. Written with Claude."""
import json, os, re, sys; from pathlib import Path
tag, dump = sys.argv[1:3]; H = Path(__file__).resolve().parent; V8 = H.parent / "v89nb"; os.environ["TAG"] = tag; sys.argv = ["x"]; sys.path.insert(0, str(V8)); from score89 import *
LETTER = re.compile(r"(?i)answer\W{0,6}(?:result\W{0,3})?([AB])\b"); P = {r["id"]: r["p"] for r in map(json.loads, open(H / "out366.jsonl"))}; own_votes, soft_votes = {}, {}
for m in ("test", "style", "orig"):
    comps, zero = json.load(open(V8 / f"cache/comp_{m}{tag}.json")), json.load(open(V8 / f"cache/comp_{m}{tag}.json")); T = {}
    for l in open(V8 / f"cache/dump_think_{m}{dump}.jsonl"):
        r = json.loads(l); key, order, number = r["key"].rsplit("|", 2); s = 1 if order == "old first" else -1
        for n, text in enumerate(r["texts"]):
            hit = LETTER.findall(text); p = P.get(f"{r['id']}.{n}") if not hit else None; assert hit or p, (r["key"], "no completed answer"); v = (s if hit[-1].upper() == "B" else -s) if hit else s * (p["b"] - p["a"]); T.setdefault(key, {}).setdefault(int(number), []).append((v, bool(hit)))
    for k, c in comps.items():
        if k not in T: assert not c["think"], k; continue
        names = ["rules", "none"] if c["chosen"] else ["none"]; assert sorted(x for n in T[k] for x, own in T[k][n] if own) == sorted(x for v in c["think"].values() for x in v if x), (k, T[k], c["think"])
        c["think"] = {names[n]: [x for x, _ in v] for n, v in sorted(T[k].items())}; zero[k]["think"] = {names[n]: [x if own else 0 for x, own in v] for n, v in sorted(T[k].items())}
        t = k.split("|")[0]; good = (lambda x: V.K(x) == V.K(L[m][t]["ref"])) if m != "test" else (lambda x: V.K(x) in OK[t]) if t in OK and t in READ else None
        if good:
            a, b = good(json.loads(c["new"])), good(json.loads(c["old"]))
            if a != b: [(own_votes if own else soft_votes).setdefault(m, []).append(x if a else -x) for n in T[k] for x, own in T[k][n]]
    for end, C_ in (("l", comps), ("0", zero)): json.dump(C_, open(V8 / f"cache/comp_{m}{tag}{end}.json", "w")); (V8 / f"cache/duels_{m}{tag}{end}.json").write_text("{}")
rate = lambda v: f"{sum((x > 0) + (x == 0) / 2 for x in v):.0f} of {len(v)} ({sum((x > 0) + (x == 0) / 2 for x in v) / max(1, len(v)):.0%}, mean {sum(v) / max(1, len(v)):+.2f})"
for name, D in (("answers that name a result", own_votes), ("completed answers", soft_votes)): print(tag, name, "| right:", {m: rate(v) for m, v in D.items()}, "| all", rate([x for v in D.values() for x in v]))
