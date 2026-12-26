"""E435 (rule written in EXPERIMENTS.md before this was run): the content of the answer stays as version 101 decided it, its FORM (true/false or 1/0, None or -1, pairs or one list, order, letter case) is taken from Coder-7B's eight forms that show solved tasks.
Rule F, short descriptions only: among the results with the same content as the present answer take the one with the highest mean share; it must have a share of at least 0.10 and at least twice the present answer's share.
Usage: form435.py [test] (test only if the rule passed). Generative AI usage: written with help from Claude."""
import csv, json, math, os, sys
from collections import Counter
SHOW = "test" in sys.argv; HF = os.path.dirname(os.path.abspath(__file__)); OF = os.path.dirname(HF); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{OF}/v89nb"); csv.field_size_limit(10**9)
from score89 import BE, V, signal, total
FORMSF = [f"e426/shares_{x}" for x in ("header", "page", "middle")] + [f"e430/shares_{x}" for x in ("rand_header", "rand_page", "rand_middle", "quirk", "hundred")]; SF = [json.load(open(f"{OF}/{f}.json")) for f in FORMSF]
LABF = json.load(open(f"{OF}/v89nb/cache/lab89.json")); OWNF = json.load(open(f"{OF}/v89nb/own89.json")); KEEPF = set(json.load(open(f"{OF}/e308/kept308_form.json"))) - {f"MBPP/{x}" for x in "143 159 452 857 838 411 490".split()}
KF = lambda v: V.K(json.loads(v) if isinstance(v, str) else v); SUBF = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(f"{OF}/submission-v101.csv"))}; CF = {m: json.load(open(f"{OF}/v89nb/cache/comp_{m}_n1.json")) for m in ("orig", "short2", "test")}
plain = lambda v: json.loads(json.dumps(v)); dump = lambda v: json.dumps(v, sort_keys=True)
def atoms(v):
    if isinstance(v, dict): return [a for k, x in v.items() for a in atoms(k) + atoms(x)]
    if isinstance(v, list): return [a for x in v for a in atoms(x)]
    if isinstance(v, str):
        try: return [round(float(v), 6)]
        except ValueError: return [v.strip().lower()]
    return ["none"] if v is None else [round(float(v), 6)]
nothing = lambda v: v in (None, -1, False, "", 0) or v == [] or v == {}
def same_content(a, b):
    a, b = plain(a), plain(b)
    if not isinstance(a, list) or not isinstance(b, list) or len(a) != len(b): return False
    if all(dump(x) == dump(y) or Counter(map(str, atoms(x))) == Counter(map(str, atoms(y))) or (nothing(x) and nothing(y)) for x, y in zip(a, b)): return True
    p, q = [dump(x) for x in a], [dump(y) for y in b]; words = lambda o: all(isinstance(x, (bool, str)) for x in o)
    return 1 < len(set(p)) <= 2 and [p.index(x) for x in p] == [q.index(y) for y in q] and (words(a) or words(b))
def v101(m):
    A = {t: x["answer"] for t, x in LABF[m].items() if x["answer"]}; best = {}
    for k, c in CF[m].items():
        t = k.split("|")[0]; s = [v for v in (signal(c, x) for x in "JPT") if v is not None]
        if signal(c, "J") is None or min(s) <= 0: continue
        e = total(c, "JPTG")
        if e >= math.log(3) and e > best.get(t, (0,))[0]: best[t] = (e, c["outputs"])
    return {**A, **{t: o for t, (_, o) in best.items()}}
def shares(m, t):
    M = {}
    for s in SF:
        for r, x in s.get(f"{m}|{t}", {}).items(): M[r] = M.get(r, 0) + x / len(SF)
    return M
def changes(m, now):
    out, pairs = {}, []
    for t, a in now.items():
        M = shares(m, t); own = M.get(KF(a), 0); G = [(x, r) for r, x in M.items() if r != KF(a) and same_content(a, json.loads(r) if isinstance(r, str) else r)]
        pairs += [(t, r, x, own) for x, r in G]
        if G and max(G)[0] >= max(0.10, 2 * own): out[t] = (max(G)[1], max(G)[0], own)
    return out, pairs
if __name__ == "__main__":
    T, P = [0, 0, 0], []
    for m in ("orig", "short2"):
        now = {t: a for t, a in v101(m).items() if (m == "short2" and t in KEEPF) or m == "orig"}; ch, pairs = changes(m, now); ref = {t: KF(LABF[m][t]["ref"]) for t in now}
        n = [sum(ref[t] == KF(a) for t, a in now.items()), len(now)]; print(f"{m}: {n[0]} of {n[1]} right now; {len({t for t, *_ in pairs})} tasks with another form of the present answer among the completions")
        P += [(x - own, ref[t] == r) for t, r, x, own in pairs if x >= 0.05 and (ref[t] == r or ref[t] == KF(now[t])) and not (m == "orig" and t in BE)]
        for t, (r, x, own) in sorted(ch.items(), key=lambda z: -z[1][1] + z[1][2]):
            i = 0 if r == ref[t] else 1 if KF(now[t]) == ref[t] else 2; rule = m == "orig" and t in BE; T[i] += not rule
            print(f"  {m} {t[5:]}{' (rule task, not counted)' if rule else ''}: {('RIGHT', 'WRONG', 'neither')[i]} | {x:.2f} against {own:.2f} | {dump(plain(now[t]))[:80]} -> {str(r)[:80]}")
    a, b = [x for x, y in P if y], [x for x, y in P if not y]; print(f"other forms with a share of at least 0.05: {len(a)} right, {len(b)} wrong; separation of the lead {sum((x > y) + .5 * (x == y) for x in a for y in b) / max(1, len(a) * len(b)):.3f}")
    print(f"rule F: right {T[0]}, wrong {T[1]}, neither {T[2]} ->", main := "PASSED for the main file" if T[0] >= 3 * T[1] and .31 * T[0] - T[1] > 0 else "possible for the second file" if T[0] >= 2 * T[1] and T[0] else "failed")
    if SHOW and main != "failed":
        for t, (r, x, own) in changes("test", {t: o for t, o in SUBF.items() if OWNF[t]})[0].items(): print("test", t, f"{x:.2f} against {own:.2f}", json.dumps(SUBF[t])[:90], "->", str(r)[:90])
