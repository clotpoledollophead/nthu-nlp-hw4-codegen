"""E246: the second answers of both reasoning models (5 similar solved tasks + the short reading guide, prompt ES of E216) on all disputed test tasks, merged in way A of E221 (7B 1 vote per program, Qwen3-8B after
self-repair 10, the new programs of both models 10), which gives 106 + 114 = 220 on the labelled tasks (V87: 219). The same prompt and the same vote for every task. Lists the changed answers for the blind reading.
Rule, written before any test result (12-23 21:36): blind reading of all changes, clearly better >= clearly worse + 4 and >= 3 x clearly worse. Usage: eval246.py. Written with Claude."""
import csv, os, sys; sys.argv = sys.argv[:1]; H6 = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(H6, "../e221")); sys.path[:0] = [os.getcwd(), "../e216"]
from eval221 import *
NB = O / "v87nb"; csv.field_size_limit(10**9); old = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(O / "submission-v87.csv"))}; store6 = os.path.join(H6, "outs246.json"); D6 = json.load(open(store6)) if os.path.exists(store6) else {}; cuts = Counter()
jobs = []
for m in ("q3", "q35"):
    for i in (0, 1):
        for r in map(json.loads, open(NB / f"second{m[1:]}_out.{i}.jsonl")):
            cuts[m] += sum(r["cut"])
            if r["id"] in old and f"{m}|{r['id']}" not in D6: jobs.append((f"{m}|{r['id']}", r["id"], r["texts"]))
for (k, *_), o in zip(jobs, g["sandbox_pool"].map(lambda j: [g["collect_outputs"](ROW[j[1]], g["clean_code"](x, ROW[j[1]])) for x in j[2]], jobs)): D6[k] = o
json.dump(D6, open(store6, "w")); new = {}
for k, o in D6.items(): m, t = k.split("|"); new.setdefault(t, {})[m] = o
full = [t for t in new if len(new[t]) == 2]; print(len(full), "test tasks with second answers of both models | reasoning cut", dict(cuts)); ch = {}
for kind in "AB":
    c = {}
    for t in full:
        k = vote(V.TEST[t], new[t], kind)
        if k is None or k == V.K(old[t]): continue
        c[t] = next(o for o in V.TEST[t]["c7"] + V.TEST[t]["q3"] + V.TEST[t]["q3first"] + V.TEST[t]["q35"] + new[t]["q3"] + new[t]["q35"] if o and V.K(o) == k)
    ch[kind] = c; aff = [t for t in KNOWN if t in c]; print(f"way {kind}: {len(c)} answers change; like V85 on the 24 affected tasks: {sum(V.K(c.get(t, old[t])) == V.K(V.V85[t]) for t in KNOWN)} (V87: {sum(V.K(old[t]) == V.K(V.V85[t]) for t in KNOWN)})")
SP = json.load(open(O / "e247/split247lm.json")); json.dump({k: {t: o for t, o in v.items() if SP["test"][t] < SP["cut"]} for k, v in ch.items()}, open(os.path.join(H6, "changes_test.json"), "w"))  # only tasks with rewritten descriptions
