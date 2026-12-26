"""Where do the eight complete new forms of Coder-7B (E426: near_*, E430: rand_*, quirk, hundred) prefer another result than version 101 on the short test descriptions? Only to find errors by reading; no single answer is changed. Usage: other_answers.py [least lead]. Written with help from Claude."""
import csv, json, os, re, sys
least = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
HO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{HO}/v89nb"); csv.field_size_limit(10**9)
from score89 import V, signal
K = lambda v: V.K(json.loads(v) if isinstance(v, str) else v); OWN = json.load(open(f"{HO}/v89nb/own89.json")); R = {json.loads(l)["task_id"]: json.loads(l) for l in open(f"{HO}/../data/test.jsonl")}
SUB, SEC = ({r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(f"{HO}/{f}"))} for f in ("submission-v101.csv", "e420/second101_order.csv")); C = json.load(open(f"{HO}/v89nb/cache/comp_test_n1.json"))
N, F = [f"e426/shares_{x}" for x in ("header", "page", "middle")], [f"e430/shares_{x}" for x in ("rand_header", "rand_page", "rand_middle", "quirk", "hundred")]; S = {f: json.load(open(f"{HO}/{f}.json")) for f in N + F}
def mean(t, fs):
    M = {}
    for f in fs:
        for r, x in S[f].get(f"test|{t}", {}).items(): M[r] = M.get(r, 0) + x / len(fs)
    return M
L = []
for t in OWN:
    if not OWN[t]: continue
    a = K(SUB[t]); n, f = mean(t, N), mean(t, F); m = {r: (3 * n.get(r, 0) + 5 * f.get(r, 0)) / 8 for r in {*n, *f}}
    if not m: continue
    top = max(m, key=m.get)
    if top != a and m[top] - m.get(a, 0) >= least: L.append((m[top] - m.get(a, 0), t, top, m[top], m.get(a, 0), n.get(top, 0) - n.get(a, 0), f.get(top, 0) - f.get(a, 0)))
print(sum(OWN.values()), "short descriptions;", len(L), "with another preferred result")
for lead, t, top, x, y, dn, df in sorted(L, reverse=True):
    c = next((c for k, c in C.items() if k.split("|")[0] == t and K(c["new"]) == top), None); j = signal(c, "J") if c else None; d = re.sub(r"^Write a (python )?function (to|that|which) ", "", R[t]["prompt"].split("\n\nImplement")[0]); h = re.search(r"def .*", R[t]["prompt"]).group(0)[4:-1]
    print(f"\n## {t[5:]}  other {x:.2f}, present {y:.2f} (similar {dn:+.2f}, other examples {df:+.2f}), J {'-' if j is None else f'{j:+.2f}'}{'  [second file has another answer]' if K(SEC[t]) != K(SUB[t]) else ''}\n{d[:330]} | {h}")
    o = json.loads(top) if isinstance(top, str) else top
    for i, a in enumerate(R[t]["inputs"][:4]): print(f"   {a[:120]} | present {json.dumps(SUB[t][i])[:90]} | other {json.dumps(o[i])[:90] if isinstance(o, list) and i < len(o) else '?'}")
