"""E244: what do the checks of Qwen3.5-9B after step 6 change? Every answer is a (possibly fixed) program; it is run, and the old answer is replaced only if at least three of the four programs return the
same new results (the rule of step 6). Rule, written before any result (12-23 21:12): (1) labelled tasks: not fewer right answers than V87 in either wording (104, 115) and at least 220 together;
(2) test: all changed answers are read by description only; clearly better >= clearly worse + 3, or, with fewer than five changes, more better than worse and none clearly worse.
Usage: eval244.py lab|test ANSWERS.jsonl [ANSWERS.jsonl ...]. Written with Claude."""
import os, sys; ARG = [sys.argv[1]] + [os.path.abspath(p) for p in sys.argv[2:]]; sys.argv = sys.argv[:1]; sys.path[:0] = ["../e213", "../e221"]
from common213 import *
import schemes213 as V, csv
from collections import Counter
H4 = Path(__file__).resolve().parent; part = ARG[0]; store = H4 / f"outs_{part}.json"; D = json.load(open(store)) if store.exists() else {}; A = {}; cut = Counter()
for p in ARG[1:]:
    for r in map(json.loads, open(p)): A[r["id"][2:]] = r; cut.update(r["cut"])
rows = {"orig": ROW, "style": VAL, "test": ROW}; todo = [k for k in A if k not in D]
def programs(k): s, t = k.split("|"); return [g["clean_code"](x, rows[s][t]) for x in A[k]["texts"]]
for k, o in zip(todo, g["sandbox_pool"].map(lambda k: [g["collect_outputs"](rows[k.split("|")[0]][k.split("|")[1]], c) if c else [] for c in programs(k)], todo)): D[k] = o
json.dump(D, open(store, "w")); csv.field_size_limit(10**9)
if part == "test": now = {f"test|{r['task_id']}": json.loads(r["outputs"]) for r in csv.DictReader(open(O / "submission-v87.csv"))}
else: now = json.load(open(H4 / "lab.winners.json"))
def new(k, need):
    c = Counter(V.K(o) for o in D[k] if o and not V.none(o) and V.K(o) != V.K(now[k]))
    if not c or c.most_common(1)[0][1] < need: return None
    return next(o for o in D[k] if o and V.K(o) == c.most_common(1)[0][0])
print(f"{len(A)} tasks checked, reasoning cut in {cut[True]} of {sum(cut.values())} | all four checks keep the answer: {sum(all(V.K(o) == V.K(now[k]) for o in D[k]) for k in A)}, at least one other result: {sum(any(o and V.K(o) != V.K(now[k]) for o in D[k]) for k in A)}")
if part == "test":
    ch = {k: new(k, 3) for k in A}; ch = {k: o for k, o in ch.items() if o}; json.dump({k.split("|")[1]: o for k, o in ch.items()}, open(H4 / "changes_test.json", "w")); two = [k for k in A if new(k, 2) and k not in ch]
    for k in sorted(ch, key=lambda k: int(k.split("/")[1])):
        t = k.split("|")[1]; d = [i for i, (a, b) in enumerate(zip(now[k], ch[k])) if V.K([a]) != V.K([b])]; print(f"--- {t[5:]}{' *' if t in KNOWN else ''}: {' '.join(RAW[t]['prompt'].split(chr(10) + chr(10) + 'Implement')[0].split())}"); [print(f"   {str(ROW[t]['inputs'][i])[:150]}\n      V87 {json.dumps(now[k][i])[:170]}\n      new {json.dumps(ch[k][i])[:170]}") for i in d[:2]]
    print(len(ch), "answers change:", " ".join(k.split("/")[1] for k in ch), "| only two of four agree:", " ".join(k.split("/")[1] for k in two)); raise SystemExit
M = {"orig": json.load(open(O / "e221/pool221.json")), "style": V.VAL}; REF = {t: V.K(json.loads(v) if isinstance(v, str) else v) for t, v in json.load(open(O / "e209/ref.json")).items()}
base = {f"{s}|{t}": V.K(V.answer(M[s][t])) == REF[t] for s in M for t in M[s]}; print("V87:", {s: sum(v for k, v in base.items() if k.startswith(s)) for s in M}, sum(base.values()))
for need in (3, 4, 2):
    ok = dict(base); ch = [k for k in A if new(k, need)]; [ok.__setitem__(k, V.K(new(k, need)) == REF[k.split("|")[1]]) for k in ch]; T = {s: sum(v for k, v in ok.items() if k.startswith(s)) for s in M}; f = lambda L: " ".join(k[0] + k.split("/")[1] for k in L) or "-"
    print(f"at least {need} of 4 agree: {T['orig']} + {T['style']} = {sum(T.values())} | {len(ch)} answers replaced: better {f([k for k in ch if ok[k] and not base[k]])} | worse {f([k for k in ch if base[k] and not ok[k]])} | wrong before and after {f([k for k in ch if not base[k] and not ok[k]])}", ("| PASSES (1)" if T["orig"] >= 104 and T["style"] >= 115 and sum(T.values()) >= 220 else "| does not pass (1)") if need == 3 else "")
print("tasks V87 gets wrong:", sum(not v for v in base.values()), "| of them at least one check finds the right result:", f([k for k in A if not base[k] and any(o and V.K(o) == REF[k.split('|')[1]] for o in D[k])]))
