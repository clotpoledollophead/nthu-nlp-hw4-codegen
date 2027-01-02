"""Idea U: which version is the best SECOND final submission next to V77? Expected gain on the 400 private tasks of taking the better of the
two = E[max(0, D)], D = (tasks only the second has right) - (tasks only V77 has right). My estimates of P(V77 right) and P(the other version's
answer right) for every task where they differ; each task is private with probability 2/3. Written with Claude."""
import itertools, sys
P = {"411": (.62, .33), "159": (.70, .28), "22": (.75, .24), "387": (.60, .35), "544": (.65, .30), "613": (.65, .30), "819": (.45, .45), "857": (.68, .28), "696": (.65, .30), "104": (.75, .22), "534": (.80, .18), "302": (.80, .18), "26": (.95, .04), "218": (.85, .10), "838": (0, 0)}
def emax(ts, q=2 / 3):
    d = {0: 1.0}
    for t in ts:
        a, b = P[t]; e = {}
        for k, p in d.items():
            for s, w in ((1, q * b), (-1, q * a), (0, 1 - q * (a + b))): e[k + s] = e.get(k + s, 0) + p * w
        d = e
    return sum(max(0, k) * p for k, p in d.items()), sum(k * p for k, p in d.items())
if __name__ == "__main__":
    for nm, ts in {"V76 (411)": ["411"], "V79 (411, 159)": ["411", "159"], "V78 (22, 159)": ["22", "159"], "411+819": ["411", "819"], "411+819+387": ["411", "819", "387"], "411+819+387+544+613+696": ["411", "819", "387", "544", "613", "696"], "all 10 most open": ["411", "819", "387", "544", "613", "696", "857", "159", "22", "104"]}.items():
        g, m = emax(ts); print(f"{nm:32} better of the two: +{g:.2f} tasks (+{g / 400:.4f} private) | on its own: {m:+.2f} tasks")
