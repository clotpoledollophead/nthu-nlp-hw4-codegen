"""Idea A: on original (unrewritten) descriptions, trust a strong 7B majority over the reasoning models. Style = word-level Naive Bayes
(train/dev descriptions vs test descriptions that start with 'to return'). Dev labels only; the test part prints changes. Written with Claude."""
import csv, json, math, re, sys
from collections import Counter
sys.path.insert(0, ".")
import try73 as T
J = lambda p: [json.loads(l) for l in open(p, encoding="utf-8-sig") if l.strip()]; D = lambda r: r["prompt"].split("\n\nImplement")[0].replace("\n", " ")
test = {r["task_id"]: r for r in J("../../data/test.jsonl")}; solved = {r["task_id"]: r for f in ("train", "dev") for r in J(f"../../data/{f}.jsonl")}
W = lambda d: set(re.findall(r"[a-z]+(?:-[a-z]+)*", re.sub(r"https?://\S+", "", d.lower()))) - {"return", "write", "a", "function", "to"}
A = [W(D(r)) for r in solved.values()]; B = [W(D(r)) for r in test.values() if re.match(r"Write a (python )?function to return", D(r))]
ca, cb = Counter(w for d in A for w in d), Counter(w for d in B for w in d)
def original(d):
    """log odds that a description is an original one"""
    s = 0
    for w in W(d): s += math.log((ca[w] + 0.5) / (len(A) + 1)) - math.log((cb[w] + 0.5) / (len(B) + 1))
    return s + (6 if "python function" in d.lower() else -6 if re.match(r"Write a (python )?function to return", d) else 0)
if __name__ == "__main__":
    print("train/dev judged original:", sum(original(D(r)) > 0 for r in solved.values()), "of", len(solved)); sc = {t: original(D(r)) for t, r in test.items()}
    print("test judged original:", sum(v > 0 for v in sc.values()), "of", len(sc))
    Q = json.load(open("../v77/pool_test.json")); K = T.K
    top = lambda e, s: (Counter(k for k, b, _ in e.get(s, []) if k).most_common(1) or [(None, 0)])[0]
    F = {r["task_id"]: r["outputs"] for r in csv.DictReader(open("../submission-v77.csv"))}
    same = lambda x, y: x is not None and y is not None and K(json.loads(x)) == K(json.loads(y))
    # dev: original descriptions with references
    print("\ndev tasks where the 7B's majority (>= 50%) differs from a reasoning model's majority:")
    for t, e in Q.items():
        if t in solved:
            a, n = top(e, "c7"); b, _ = top(e, "q3"); c, _ = top(e, "q35")
            if a and n / 40 >= 0.5 and not (same(a, b) and same(a, c)): print("  ", t, f"7B {n}/40", a[:60], "| Q3", (b or "")[:60], "| Q3.5", (c or "")[:60], "| asserts", [x.split("==")[-1].strip()[:30] for x in solved[t]["test_list"]])
    print("\ntest tasks where the 7B's majority (>= 70%) differs from V77's answer:")
    for t, f in F.items():
        a, n = top(Q[t], "c7")
        if a and n / 40 >= 0.7 and not same(a, f):
            print(f"  {t[5:]} style {sc[t]:+.1f} 7B {n}/40 {a[:80]} | V77 {f[:80]} | {D(test[t])[17:200]}")
