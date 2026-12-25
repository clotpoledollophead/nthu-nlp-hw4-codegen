"""E414, analysis: every yes/no result that is the same for all calls, over all saved comparisons (present answers and rivals) of the labelled and the
practice tasks: how often is it right? And which result would replace it: the best supported rival that contains both values. Written with Claude."""
import collections, json, os
O7 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load = lambda m, tag: json.load(open(f"{O7}/v89nb/cache/comp_{m}{tag}.json"))
LAB = json.load(open(f"{O7}/v89nb/cache/lab89.json"))
norm = lambda v: json.dumps(json.loads(json.dumps(json.loads(v) if isinstance(v, str) else v), parse_int=float), sort_keys=True)
val = lambda v: json.loads(v) if isinstance(v, str) else v
yes = lambda v: isinstance(v, list) and len(v) > 1 and all(isinstance(x, bool) for x in v)
one = lambda v: yes(v) and len(set(v)) == 1
def seen(m, tag):
    """{task: (present answer, [rivals in the order of the notebook])}"""
    out = {}
    for k, c in load(m, tag).items(): out.setdefault(k.split("|")[0], (c["old"], []))[1].append((int(k.split("|")[1]), c["new"]))
    return {t: (a, [x for _, x in sorted(r)]) for t, (a, r) in out.items()}
for m, tag in (("orig", "_v100"), ("style", "_v100")):
    S = seen(m, tag); right = wrong = 0; tasks = set(); fix = []
    for t, x in LAB[m].items():
        a, r = S.get(t, (json.dumps(x["answer"]), [])); ref = norm(x["ref"])
        for v in [a, *r]:
            if one(val(v)): right += norm(v) == ref; wrong += norm(v) != ref; tasks.add(t[5:])
        if one(val(x["answer"])):
            new = next((v for v in r if yes(val(v)) and not one(val(v))), None); fix.append((t[5:], new, "right" if new and norm(new) == ref else "wrong" if new else "nothing to choose"))
    print(f"{m}: yes/no references {sum(yes(val(x['ref'])) for x in LAB[m].values())}, one-sided {sum(one(val(x['ref'])) for x in LAB[m].values())} | one-sided results of the programs: {right} right, {wrong} wrong, in tasks {sorted(tasks, key=int)} | answers replaced: {fix}")
S = seen("test", "_v100"); own = json.load(open(f"{O7}/v89nb/own89.json")); hit = []
for t, (a, r) in S.items():
    if any(yes(val(v)) for v in [a, *r]) and any(one(val(v)) for v in [a, *r]): hit.append((t[5:], "answer" if one(val(a)) else "rival", "short" if own[t] else "precise"))
print("test: tasks in which some result is one-sided:", len(hit), hit)
t = "MBPP/26"; print(t, "answer", S[t][0], "rivals in order", S[t][1])
