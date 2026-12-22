"""V75: compare the answers from the restated descriptions (para75.py) with the pipeline's vote.
  python read75.py val  [HW4_VAL=...]   how often the restatements are right when they disagree with the vote (real answers)
  python read75.py test                 test tasks where >= 2 of 3 restatements agree on another answer, with the restatements
Outputs are cached in ../v75/outs_SET.json."""
# Generative AI usage: written with help from Claude (Anthropic).
import glob, json, re, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parent.parent))
import common47 as C
import rules58 as R58
from try73 import K, base, none
g = C.g; SET = sys.argv[1]; R58.SET_ORDER = True; P = Path("../v75")
ROWS = {("V:" if SET == "val" else "") + r["task_id"]: r for r in (C.DEV if SET == "val" else C.TEST)}
rest = {x["id"]: x["texts"][0].strip() for x in map(json.loads, open(P / "rest.jsonl"))}
cf = P / f"outs_{SET}.json"; cache = json.loads(cf.read_text()) if cf.exists() else {}
todo = {}
for f in glob.glob(str(P / "ans.p*.jsonl")):
    for x in map(json.loads, open(f)):
        i = x["id"].split("|")[0]
        if i in ROWS and x["id"] not in cache:
            code = g["clean_code"](x["texts"][0], ROWS[i]); todo[x["id"]] = (ROWS[i], code, x["cut"][0])
ks = list(todo)
for k, o in zip(ks, g["sandbox_pool"].map(lambda k: g["collect_outputs"](todo[k][0], todo[k][1]) if todo[k][1] else [], ks)):
    cache[k] = [o or [], todo[k][2]]
cf.write_text(json.dumps(cache))
pool = json.load(open(f"../v73/pool_{SET}.json"))
final = {}
if SET == "test":
    import csv
    v = sys.argv[2] if len(sys.argv) > 2 else "v73"
    final = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(f"../submission-{v}.csv"))}
D = lambda r: r["prompt"].split("\n\nImplement")[0]
st, show = Counter(), []
for i, r in ROWS.items():
    A = {s: cache[f"{i}|{s}"] for s in "abc" if f"{i}|{s}" in cache}
    if len(A) < 3: st["not finished"] += 1; continue
    t = r["task_id"]; v = final.get(t) if SET == "test" else (lambda w: json.loads(w) if w else None)(base(pool[t])[0])
    V = K(v) if v else None
    outs = {s: (K(R58.normalize(D(r), o)) if o and not all(x is None for x in o) else None) for s, (o, c) in A.items()}
    c = Counter(k for k in outs.values() if k); top, n = c.most_common(1)[0] if c else (None, 0)
    same = sum(k == V for k in outs.values()); st[f"{same} of 3 same as the vote"] += 1
    if SET == "val":
        ref = pool[t].get("ref")
        if not ref: continue
        ok = V == K(ref); st["vote right" if ok else "vote wrong", f"{same} same"] += 1
        if n >= 2 and top != V: st["2+ agree on another answer:", "restatements right" if top == K(ref) else "vote right" if ok else "both wrong"] += 1; show.append((n, i, r, v, json.loads(top), "RESTATED RIGHT" if top == K(ref) else "vote right" if ok else "both wrong"))
        elif same == 0: st["no agreement, none same as the vote:", "one restatement right" if K(ref) in outs.values() else "vote right" if ok else "all wrong"] += 1
    elif n >= 2 and top != V: show.append((n, i, r, v, json.loads(top), ""))
    elif same == 0 and n: show.append((1, i, r, v, json.loads(top), "(three different answers)"))
for k, n in sorted(st.items(), key=str): print(n, k)
show.sort(key=lambda x: -x[0])
for n, i, r, v, q, lab in show:
    j = next((j for j in range(len(q)) if v and K(v[j]) != K(q[j])), 0)
    s = next((s for s in "abc" if K(R58.normalize(D(r), cache[f"{i}|{s}"][0] or [])) == K(q)), "a")
    print(f"\n{i[-6:]} {n}/3 {lab} | {re.sub(r'^Write a (python )?function (to|that|which) ', '', D(r))[:200]} | {r['entry_point']}\n   {r['inputs'][j][:100]} | vote {json.dumps(v[j])[:90] if v else None} | restated {json.dumps(q[j])[:90]}\n   ({s}) {rest[f'{i}|{s}'][:330]!r}")
