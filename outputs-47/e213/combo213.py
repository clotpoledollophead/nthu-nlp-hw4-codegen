"""E213: whole votes that also use the answers to the guide prompts. Pools: 7B (40), Qwen3-8B after repair (4) and first (4), Qwen3.5-9B (4), each with the plain prompt, plus guide answers of
both Qwen models (files given as arguments). Known tasks: V85's answer as proxy; labelled: labels. Usage: combo213.py q35=FILE[,FILE] q3=FILE[,FILE]. Written with Claude."""
import sys
from common213 import *
import schemes213 as V
from collections import Counter
KNOWN2 = [t for t in KNOWN]; store = H / "outs213.json"; C = json.load(open(store)) if store.exists() else {}
def load(files, tag):
    D = {}
    for f in files:
        for r in map(json.loads, open(f)):
            k = r["id"].split("|")
            if k[0] not in ("P", "L", tag): continue
            t = k[1]; row = ROW[t] if t in KNOWN else VAL[t]; key = f"{f}|{r['id']}|{len(r['texts'])}"
            if key not in C: C[key] = list(g["sandbox_pool"].map(lambda s: g["collect_outputs"](row, g["clean_code"](s, row)), r["texts"]))
            D.setdefault(t, []).extend(C[key])
    json.dump(C, open(store, "w")); return D
def vote(groups, agree=0, reasoners=()):
    s, first = Counter(), {}
    for outs, w in groups:
        for o in outs:
            if o and not V.none(o): k = V.K(o); s[k] += w; first.setdefault(k, len(first))
    a = max(s, key=lambda k: (s[k], -first[k])) if s else "[]"
    if agree:
        c = Counter(V.K(o) for outs in reasoners for o in outs if o and not V.none(o))
        if c and c.most_common(1)[0][1] >= agree: a = c.most_common(1)[0][0]
    return a
if __name__ == "__main__":
    arg = dict(x.split("=") for x in sys.argv[1:]); G35 = load(arg["q35"].split(","), "P") if "q35" in arg else {}; G3 = load(arg["q3"].split(","), "P") if "q3" in arg else {}
    good = {**{t: V.K(V.V85[t]) for t in KNOWN}, **{t: V.K(V.ref[t]) for t in V.VAL}}
    for part, ids, pool in (("known", KNOWN, V.TEST), ("labelled", [t for t in V.VAL if t in G35 or t in G3], V.VAL)):
        if not ids: continue
        W = lambda t, w7, p3, p35, g3, g35: [(pool[t]["c7"], w7), (pool[t]["q3"], p3), (pool[t]["q35"], p35), (G3.get(t, []), g3), (G35.get(t, []), g35)]
        print(f"== {part}: {len(ids)} tasks; notebook's vote {sum(V.K(V.answer(pool[t])) == good[t] for t in ids)}")
        for name, w in {"7B 1, plain 10/10": (1, 10, 10, 0, 0), "7B 1, guide 10/10": (1, 0, 0, 10, 10), "7B 1, plain 5/5 + guide 5/5": (1, 5, 5, 5, 5), "7B 1, plain 10/0 + guide 0/10": (1, 10, 0, 0, 10), "7B 1, plain 0/10 + guide 10/0": (1, 0, 10, 10, 0),
                        "7B 1, plain 5/5": (1, 5, 5, 0, 0), "7B 1, guide 5/5": (1, 0, 0, 5, 5), "7B 1, guide 0/10": (1, 0, 0, 0, 10), "7B 1, guide 7/7": (1, 0, 0, 7, 7), "guide 10/10 only": (0, 0, 0, 10, 10), "7B 2, plain 5/5 + guide 5/5": (2, 5, 5, 5, 5)}.items():
            for ag in (0, 7):
                a = {t: vote(W(t, *w), ag, (G3.get(t, []) if w[3] else pool[t]["q3first"], G35.get(t, []) if w[4] else pool[t]["q35"])) for t in ids}; ok = [t[5:] for t in ids if a[t] == good[t]]
                print(f"{name:32s} agree {ag}: {len(ok)} {' '.join(ok) if part == 'known' else 'wrong: ' + ' '.join(t[5:] for t in ids if a[t] != good[t])}")
