"""E398, analysis on saved answers: is the comparison that sees 12 similar tasks of the collection (EP: short sentence -> exact description) more reliable when a really similar task exists? Similarity = shared words of sentence and header (Jaccard), as used to pick the 12 tasks. Prints the separation of J, EP and J + EP + P by the similarity of the nearest task, for the practice set and the labelled tasks (without rule tasks), and lists the test comparisons with a very similar task. Written with Claude."""
import os, sys, json, re; H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7); __file__ = f"{O7}/e396/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\":")[0], "count396", "exec"), globals())
SF = json.load(open(f"{O7}/e308/short308.json")); KF = json.load(open(f"{O7}/e308/kept308.json")); T9 = {r["task_id"]: r for r in map(json.loads, open(f"{O7}/../data/test.jsonl"))}
words9 = lambda text: set(re.findall(r"[a-z]+", text.lower())); desc = lambda p: re.sub(r"\s*https?://\S+|\s*geeksforgeeks\S+", "", " ".join(p.split("\n\nImplement")[0].split())); head = lambda p: p.split("def ")[-1].split("\n")[0]; sw = lambda p, s: words9(s + " def " + head(p))
FW = {t: sw(T9[t]["prompt"], SF[t]) for t in KF}
def near(t, p):
    a = sw(p, desc(p)); r = sorted(((len(a & w) / max(len(a | w), 1), u) for u, w in FW.items() if u != t), reverse=True); return r[0], sum(x for x, u in r[:3]) / 3
ROWS9 = []
for m in ("short2", "orig", "test"):
    for t, k, y, J, P, T, tot in rows(m):
        EP = signal(D[m][k], "EP")
        if EP is None: continue
        (s1, u), s3 = near(t, L[m][t]["prompt"] if m != "test" else T9[t]["prompt"]); ROWS9.append((m, t, k, y, J, P, EP, s1, u, s3))
def area(R): p, q = [s for y, s in R if y], [s for y, s in R if not y]; return sum((a > b + 1e-9) + .5 * (abs(a - b) <= 1e-9) for a in p for b in q) / (len(p) * len(q)) if p and q else float("nan")
for M in (("short2",), ("orig",), ("short2", "orig")):
    X = [r for r in ROWS9 if r[0] in M and r[3] in ("right", "wrong") and not (r[0] == "orig" and r[1] in BE)]
    for a, b in ((0, 1.01), (0, .35), (.35, .5), (.5, 1.01), (.45, 1.01), (.6, 1.01)):
        Z = [r for r in X if a <= r[7] < b]; f = lambda g: f"{area([(r[3] == 'right', g(r)) for r in Z]):.3f}"
        print(f"{'+'.join(M):12} nearest task {a:.2f}-{b:.2f}: {sum(r[3] == 'right' for r in Z):2} right {sum(r[3] == 'wrong' for r in Z):3} wrong | J {f(lambda r: r[4])} EP {f(lambda r: r[6])} P {f(lambda r: r[5])} | J+P {f(lambda r: lo(r[5]) + SAME * lo(r[4]))} J+EP+P {f(lambda r: lo(r[5]) + SAME * (lo(r[4]) + lo(r[6])))} EP+P {f(lambda r: lo(r[5]) + SAME * lo(r[6]))}")
print("test, nearest task at least 0.5 and EP > 0:"); [print(f"  {r[1][5:]:4} J{r[4]:+.2f} P{r[5]:+.2f} EP{r[6]:+.2f} similarity {r[7]:.2f} to {r[8][5:]}") for r in sorted(ROWS9, key=lambda r: -r[7]) if r[0] == "test" and r[7] >= .45 and r[6] > 0]
