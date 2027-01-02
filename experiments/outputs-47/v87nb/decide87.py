"""V87's decision for the tasks whose programs disagree, tried on saved answers: base pools (plain prompts), second-round programs with the richer prompt (E216), and choices between results
(E214/E214b). For the 24 known test tasks V85's answer is the proxy, for the labelled tasks the label. Every setting is general; which one is used is decided on the labelled tasks only.
Usage: decide87.py known|labelled KIND second_q35.jsonl second_q3.jsonl [QUESTIONS.jsonl choices_q35.jsonl choices_q3.jsonl]. Written with Claude."""
import re, sys
sys.path.insert(0, "../e213"); sys.path.insert(0, "../e216"); sys.path.insert(0, "../e214"); from common216 import *
import schemes213 as V
from collections import Counter
E = Path(__file__).resolve().parent; store = E / "outs87.json"; C = json.load(open(store)) if store.exists() else {}
def second(path, kind, rows):
    """{task: outputs} of the programs that answer the prompts KIND|task."""
    D = {}
    for r in map(json.loads, open(path)):
        k, t = r["id"].split("|")
        if k != kind or t not in rows: continue
        key = f"{path}|{r['id']}"
        if key not in C: C[key] = list(g["sandbox_pool"].map(lambda s: g["collect_outputs"](rows[t], g["clean_code"](s, rows[t])), r["texts"]))
        D[t] = C[key]
    json.dump(C, open(store, "w")); return D
def choices(questions, *answers):
    """{task: Counter(result key -> how often chosen)}"""
    q = json.load(open(questions + ".options.json")); D = {t: Counter() for t in q}
    for p in answers:
        for r in map(json.loads, open(p)):
            _, t, k = r["id"].split("|"); m = re.findall(r"answer\W{0,6}\s*(?:option\s*)?\W{0,3}([A-F])\b", r["texts"][0], re.I); o = q[t]["orders"][int(k)]
            if m and "ABCDEF".index(m[-1].upper()) < len(o): D[t][V.K(q[t]["options"][o["ABCDEF".index(m[-1].upper())]])] += 1
    return D
def tally(groups):
    s, first = Counter(), {}
    for outs, w in groups:
        for o in outs:
            if o and not V.none(o): k = V.K(o); s[k] += w; first.setdefault(k, len(first))
    return s, first
def best(s, first): return max(s, key=lambda k: (s[k], -first.get(k, 99))) if s else "[]"
def decide(m, a35, a3, ch, w7=1, plain=10, new35=10, new3=10, wc=0, need=None, gate=True):
    """One key: votes of all programs plus wc per choice; or the vote unless at least `need` choices agree."""
    base = V.K(V.answer(m))
    groups = [(m["c7"], w7), (m["q3"], plain), (m["q35"], 0 if gate else plain), (a3, new3), (a35, new35)]
    s, f = tally(groups)
    for k, c in ch.items(): s[k] += wc * c; f.setdefault(k, 99)
    a = best(s, f)
    if need and ch and ch.most_common(1)[0][1] >= need: a = ch.most_common(1)[0][0]
    return a, base
if __name__ == "__main__":
    part, kind, p35, p3 = sys.argv[1:5]; rows = ROW if part == "known" else VAL; pool = V.TEST if part == "known" else V.VAL; A35, A3 = second(p35, kind, rows), second(p3, kind, rows); CH = choices(*sys.argv[5:]) if len(sys.argv) > 5 else {}
    ids = [t for t in (KNOWN if part == "known" else V.VAL) if t in A35 or t in A3 or t in CH or part == "known"]; good = {t: V.K((V.V85 if part == "known" else V.ref)[t]) for t in ids}; rest = 0 if part == "known" else 115 - sum(V.K(V.answer(pool[t])) == good[t] for t in ids)
    print(part, len(ids), "tasks; vote now", sum(V.K(V.answer(pool[t])) == good[t] for t in ids) + rest); res = []
    for w7 in (1, 0.5):
        for plain in (10, 5, 0):
            for new35 in (10, 5, 0):
                for new3 in (10, 5, 0):
                    for wc in ((0, 5, 10) if CH else (0,)):
                        for need in ((None, 5, 6, 7, 8) if CH else (None,)):
                            ok = [t for t in ids if decide(pool[t], A35.get(t, []), A3.get(t, []), CH.get(t, Counter()), w7, plain, new35, new3, wc, need)[0] == good[t]]; res.append((len(ok) + rest, dict(w7=w7, plain=plain, new35=new35, new3=new3, wc=wc, need=need), ok))
    res.sort(key=lambda x: -x[0]); json.dump([[n, d, ok] for n, d, ok in res], open(E / f"decide87_{part}_{kind}.json", "w"))
    print("settings", len(res), "best", res[0][0], "median", res[len(res) // 2][0], "worst", res[-1][0])
    for n, d, ok in res[:12]: print(n, d, " ".join(t[5:] for t in ok) if part == "known" else "")
