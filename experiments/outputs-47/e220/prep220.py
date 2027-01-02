"""E220 (12-23, user's idea): run the inputs through our programs, then give each different set of results with the problem to a checker model, which judges it on its own (right / wrong). The checker
does not see the code, how many programs gave the result, or the other results. The prompt has the five similar solved tasks and the short guide of E216, the same text for every task.
Candidates = results of the plain programs and of the second look (ES). Usage: prep220.py known|val OUT.jsonl SAMPLES. Written with Claude."""
import random, sys
sys.path.insert(0, "../e216"); sys.path.insert(0, "../e214"); from common216 import *
import schemes213 as V
import prep214 as A
from collections import Counter
from prep214b import GUIDE_C
ASK = """{task}

{help}

Someone wrote the function for this description. It returned these results:
{results}

Are these the results that the author of the description wants? Check them call by call against every phrase of the description: what is counted or compared, which argument is which, what is returned (everything that is asked for, in the written format, one value or a list), order, repeated items and special cases. Several programmers understood this description differently, so results are not right just because they look reasonable: if another reading fits the words better, these results are wrong. Tuples and sets are shown as lists.

End with one line: "Verdict: right" or "Verdict: wrong"."""
def candidates(m, extra, most=6):
    w, first = Counter(), {}
    for L, x in ((m["c7"], 1), (m["q3"], 10), (m["q3first"], 10), (m["q35"], 10), (extra, 10)):
        for o in L:
            if o and not V.none(o): k = V.K(o); w[k] += x; first.setdefault(k, o)
    return [(k, first[k], c) for k, c in w.most_common(most) if c >= 2]
def second(part):
    """Outputs of the second look's programs (kind ES), already run by the evaluation scripts."""
    D = {}
    if part == "known":
        for m in ("q35", "q3"):
            for k, o in json.load(open(O / f"e216/outs216_{m}.json")).items():
                kind, t = k.split("|")
                if kind == "ES": D.setdefault(t, []).extend(o)
    else:
        for k, o in json.load(open(O / "v87nb/outs87.json")).items():
            path, kind, t = k.split("|")
            if "lab_ES_" in path: D.setdefault(t, []).extend(o)
    return D
def question(row, outs):
    lines = [f"{c} -> {A.short(o)}" for c, o in zip(g["call_lines"](row), outs)]; return [{"role": "user", "content": ASK.format(task=row["prompt"].rstrip(), help=examples(row, 5) + "\n\n" + GUIDE_C, results="\n".join(lines))}]
if __name__ == "__main__":
    part, out, n = sys.argv[1], Path(sys.argv[2]), int(sys.argv[3]); pool, rows = (V.TEST, ROW) if part == "known" else (V.VAL, VAL); S = second(part); P, Q = [], {}
    for t in (KNOWN if part == "known" else pool):
        c = candidates(pool[t], S.get(t, []))
        if len(c) < 2: continue
        Q[t] = [[k, w] for k, _, w in c]
        for i, (k, o, w) in enumerate(c): P.append({"id": f"V|{t}|{i}", "messages": question(rows[t], o), "n": n})
    out.write_text("".join(json.dumps(x) + "\n" for x in P)); json.dump(Q, open(str(out) + ".cand.json", "w")); good = {t: V.K((V.V85 if part == "known" else V.ref)[t]) for t in Q}
    print(part, len(Q), "tasks,", len(P), "results to judge x", n, "| wanted result among them:", sum(any(k == good[t] for k, _ in c) for t, c in Q.items()), "| average characters", sum(len(p["messages"][0]["content"]) for p in P) // len(P))
    if "show" in sys.argv: print(next(p for p in P if "/906|" in p["id"] or part != "known")["messages"][0]["content"])
