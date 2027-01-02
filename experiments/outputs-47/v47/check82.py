"""Independent brute-force check of the test tasks where the 'every phrase matters' answers differ from V80. Error finding only, never used for a submission. Written with Claude."""
import csv, json, ast, datetime, functools, itertools, sys
import style79 as S
F = {r["task_id"][5:]: json.loads(r["outputs"]) for r in csv.DictReader(open("../submission-v80.csv"))}
A = lambda t: [ast.literal_eval(c) if isinstance(c, str) else c for c in S.test["test_" + t if "test_" + t in S.test else next(k for k in S.test if k[5:] == t)]["inputs"]]
def subs(a):
    for m in range(1 << len(a)): yield [i for i in range(len(a)) if m >> i & 1]
def f160(a, b, n):
    for x in range(n // a + 1):
        if (n - a * x) % b == 0: return ["x = ", x, ", y = ", (n - a * x) // b]
    return "No solution"
def f689(a, n):
    seen, cur, k = {0}, {0}, 0
    while cur:
        if n - 1 in cur: return k
        cur = {j for i in cur for j in range(i + 1, min(n - 1, i + a[i]) + 1)} - seen; seen |= cur; k += 1
    return -1
def f60(a, n): return max(len(s) for s in subs(a[:n]) if s and all(abs(a[x] - a[y]) <= 1 for x, y in zip(s, s[1:])))
def f207(w):
    P = {}
    for s in subs(w): P.setdefault("".join(w[i] for i in s), []).append(s)
    return max(len(k) for k, v in P.items() if k == "" or any(all(p != q for p, q in zip(x, y)) for x, y in itertools.combinations(v, 2)))
def f147(t, m, n):
    go = lambda i, j: t[i][j] + (0 if i == m else max(go(i + 1, j), go(i + 1, j + 1)))
    return go(0, 0)
ds = lambda x: sum(map(int, str(x)))
def f148(n): return max(ds(a) + ds(n - a) for a in range(n + 1))
def f289(y): return ((datetime.date(y, 12, 31) - datetime.date(1, 1, 1)).days + 1) % 7
def f851(N, s): return round(s / N, 2)
def f523(p):
    r = [m for ok, m in ((any(c.isupper() for c in p), "String must have 1 upper case character."), (any(c.islower() for c in p), "String must have 1 lower case character."), (any(c.isdigit() for c in p), "String must have 1 number."), (len(p) >= 8, "String length should be atleast 8.")) if not ok]
    return r or ["Valid string."]
for t, f in dict(f160=f160, f689=f689, f60=f60, f207=f207, f147=f147, f148=f148, f289=f289, f851=f851, f523=f523).items():
    t = t[1:]; I = A(t)
    try: got = [f(*i) for i in I]
    except Exception as e: got = repr(e)
    print(t, len(I), "calls |", "V80 confirmed" if got == F[t] else f"DIFFERENT mine {got} V80 {F[t]}")
N = json.load(open("../v82/full.json"))
for t in [k[5:] for k in N if k[5:] in F and not any(N[k])] + "368 114 906 851 475 159 243 490".split():
    r = next(v for k, v in S.test.items() if k[5:] == t)
    print("\n==", t, "|", S.D(r)); print("  ", str(r["inputs"])[:700]); print("   V80", json.dumps(F[t])[:500])
