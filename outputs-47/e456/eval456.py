"""E456, scored by the rules in EXPERIMENTS.md (12-27 08:22), known tasks only. H35 = Qwen3.5-9B thinks after Qwen3-8B spoke for both results (out_slow_q3.jsonl), H8 = the other way round, H = their mean. Writes h456.json {"MODE|TASK|NEW RESULT": [H35, H8]}. Usage: eval456.py. Generative AI usage: written with help from Claude."""
import io, contextlib, os, sys, json, math, re
import numpy as np
H6 = os.path.dirname(os.path.abspath(__file__)); O6 = os.path.dirname(H6); sys.path.insert(0, f"{O6}/night"); buf = io.StringIO()
with contextlib.redirect_stdout(buf): import eval445 as E
V, L, lo, SAME = E.V, E.L, E.lo, E.SAME
HEAD = {f"{m}|{k}": d for m in ("orig", "short2", "test") for f in (f"{O6}/e452/heads_{m}.json", f"{O6}/e452/heads2_{m}.json") if os.path.exists(f) for k, d in json.load(open(f)).items()}
stat = {}
def slow(name):
    out = {}; n = miss = 0
    for r in map(json.loads, open(f"{H6}/out_slow_{name}.jsonl")) if os.path.exists(f"{H6}/out_slow_{name}.jsonl") else ():
        m, t, k, order, _ = r["id"].split("|"); d = HEAD[f"{m}|{t}|{k}"]
        for text in r["texts"]:
            a = re.findall(r"(?i)answer\W{0,6}(?:result\W{0,3})?([AB])\b", text); n += 1; miss += not a
            out.setdefault((m, t, d["new"]), []).append((1 if a[-1].upper() == "B" else -1) * (1 if order == "old first" else -1) if a else 0)
    stat[name] = (n, miss); return {k: sum(v) / len(v) for k, v in out.items()}
H35, H8 = slow("q3"), slow("q35"); mean = lambda *x: sum(y for y in x if y is not None) / sum(y is not None for y in x) if any(y is not None for y in x) else None
json.dump({"|".join(k): [H35.get(k), H8.get(k)] for k in set(H35) | set(H8)}, open(f"{H6}/h456.json", "w")); print("answers (all, without a last line):", stat, "| comparisons:", len(H35), len(H8))
X = {m: [(m, k.split("|")[0], c, E.F_new[m][k]) for k, c in E.NEW_[m].items()] for m in ("orig", "short2", "test")}
if os.path.exists(f"{O6}/e455/features455.json"):  # the new results of the second round
    for k, f in json.load(open(f"{O6}/e455/features455.json")).items(): m, t, r = k.split("\t"); X[m].append((m, t, {"new": r, "old": f["old"]}, f))
def score(x, rule):
    """Log-odds for the other result, None if the rule forbids the change."""
    m, t, c, f = x; J, P, T, k = f["J"], f["P"], f["T"], (m, t, c["new"]); a, b = H35.get(k), H8.get(k); h = mean(a, b)
    if rule == "present": need, use = (J, P, T), (J, T)
    elif rule == "a": need, use = (J, P, h), (J, h)
    elif rule == "b": need, use = (J, P, T, h), (J, T, h)
    elif rule == "c": need, use = (P, a, b), (a, b)
    else:
        if a is None or b is None or min(a, b) < 0.5 or T is not None and T <= 0: return None
        need, use, P = (a, b), (a, b), None
    if any(v is None or v <= 0 for v in need) or rule != "d" and f.get("fresh"): return None
    s = SAME * sum(map(lo, use)); s = s * len(use) / (SAME * len(use)) if P is None else (lo(P) + s) * (1 + len(use)) / (1 + SAME * len(use)); return s if s >= math.log(3) - 1e-9 else None
def choose(rule, modes, tasks=None):
    best = {}
    for m in modes:
        for x in X[m]:
            if (tasks is None or (m, x[1]) in tasks) and (s := score(x, rule)) is not None and s > best.get((m, x[1]), (-99,))[0]: best[m, x[1]] = (s, x[2])
    return best
def tally(rule, tasks):
    r = {"right": [], "wrong": [], "neither": []}
    for (m, t), (s, c) in choose(rule, ("orig", "short2"), tasks).items(): r[E.outcome(m, t, c)].append(("" if m == "orig" else "p") + t[5:])
    return r
value = lambda r: 0.31 * len(r["right"]) - len(r["wrong"]); RULES = ("present", "a", "b", "c", "d")
if __name__ == "__main__":
    auc = lambda a, b: sum((x > y) + (x == y) / 2 for x in a for y in b) / (len(a) * len(b)) if a and b else float("nan")
    for name, D in (("T", None), ("H35", H35), ("H8", H8), ("H", {k: mean(H35.get(k), H8.get(k)) for k in set(H35) | set(H8)})):
        r = []
        for m in ("orig", "short2"):
            a = [(E.outcome(m, x[1], x[2]), x[3]["T"] if D is None else D.get((m, x[1], x[2]["new"]))) for x in X[m] if (m, x[1]) in E.TASKS]; a = [(o == "right", v) for o, v in a if o != "neither" and v is not None]; r.append(f"{auc([v for y, v in a if y], [v for y, v in a if not y]):.3f} ({sum(y for y, _ in a)}/{sum(not y for y, _ in a)})")
        print(f"{name:4} labelled {r[0]} | practice {r[1]}")
    ALL = set(E.TASKS); full = {r: tally(r, ALL) for r in RULES}
    for rule, r in full.items(): print(f"{rule:8} right {len(r['right'])} ({' '.join(r['right'])}), wrong {len(r['wrong'])} ({' '.join(r['wrong'])}), neither {len(r['neither'])}, value {value(r):+.2f}")
    val = {(t, rule): value(tally(rule, {t})) for t in E.TASKS for rule in RULES}; G, B = [], []
    for s in range(20):
        parts = np.random.RandomState(s).permutation(len(E.TASKS)) % 5; q = h = 0
        for p in range(5):
            A = [t for t, z in zip(E.TASKS, parts) if z != p]; Z = [t for t, z in zip(E.TASKS, parts) if z == p]; best = max(RULES, key=lambda r: (round(sum(val[t, r] for t in A), 6), -RULES.index(r))); q += sum(val[t, best] for t in Z); h += sum(val[t, "present"] for t in Z)
        G.append(q); B.append(h)
    top = max(RULES[1:], key=lambda r: value(full[r])); ok = value(full[top]) >= value(full["present"]) + 0.5 and len(full[top]["wrong"]) <= len(full["present"]["wrong"]) + 1 and np.mean(G) > np.mean(B)
    print(f"nested {np.mean(G):+.2f} (sd {np.std(G):.2f}), present {np.mean(B):+.2f}; best rule {top} ->", "PASSED" if ok else "failed")
