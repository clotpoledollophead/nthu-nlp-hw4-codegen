"""E358: the comparison's signal without the share of "both" and "neither". Same saved answers, no new question: for every comparison and set of rules
JF = (sum p(new) - sum p(old)) / (sum p(new) + sum p(old) + 0.5) instead of J = mean(p(new) - p(old)).
Usage: forced358.py BASE DUMPTAG NAME [MODES]: takes cache/comp_MODE{BASE}.json and cache/dump_with_rules_MODE{DUMPTAG}.jsonl, dump_without_rules_... and writes cache/comp_MODE{NAME}.json with the new values of "with" and "without"
(first it checks that the plain mean reproduces the saved values). Written with Claude."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); CA = f"{H}/../v89nb/cache"; BASE, DUMP, NAME = sys.argv[1:4]; MODES = sys.argv[4:] or ["test", "style", "orig"]; HALF = 0.5
for m in MODES:
    C = json.load(open(f"{CA}/comp_{m}{BASE}.json")); D = {}
    for w in ("with", "without"):
        f = f"{CA}/dump_{w}_rules_{m}{DUMP}.jsonl"
        for r in map(json.loads, open(f)) if os.path.exists(f) else (): k, o = r["key"].rsplit("|", 1); D.setdefault((k, w), []).extend((p["b"], p["a"]) if o == "old first" else (p["a"], p["b"]) for p in r["p"])
    far, n, ties = 0, 0, []
    for k, c in C.items():
        for w in ("with", "without"):
            v = D.get((k, w))
            if c.get(w) is None or not v: continue
            n += 1; far += abs(sum(a - b for a, b in v) / len(v) - c[w]) > .02; s, o = sum(a for a, _ in v), sum(b for _, b in v); ties.append(1 - (s + o) / len(v)); c[w] = (s - o) / (s + o + HALF)
    json.dump(C, open(f"{CA}/comp_{m}{NAME}.json", "w")); print(m, len(C), "comparisons;", n, "values replaced;", far, "did not match the saved mean; mean share of both/neither", round(sum(ties) / max(1, len(ties)), 3))
