"""E258, step 1: the two results of every comparison pair of E242c in their true Python form. The stored results have lists in place of tuples and sets, and the judge then rejects a right answer because "neither result
returns tuples". Here one program behind each result (the shortest) runs again on the calls that differ, and repr() of what it returns is kept. No label is used. Writes typed258.json. Written with Claude."""
import os; os.environ["CUDA_VISIBLE_DEVICES"] = ""; os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import sys; sys.path[:0] = ["../e213", "../v85nb", "../e241"]
from common213 import *; import schemes213 as V
import imports241 as F, re
from collections import Counter
H = Path(__file__).resolve().parent; J = lambda p: [json.loads(l) for l in open(p)]; D = O / "v85nb/run_gen4"; W = {r["task_id"]: r for r in g["TASKS"]}; cut = lambda x: re.split(r"\n(?:# (?:Task|Function|Call):|```)", x)[0].strip("\n")
PAIRS = {k: v for p in ("test_rw", "test_all", "lab", "lab2") for k, v in json.load(open(O / f"e242/{p}.jsonl.pairs.json")).items()}; NEED = {tuple(k.split("|")[:2]) for k in PAIRS}
B = {k: {} for k in NEED}; rows = {"test": ROW, "orig": ROW, "style": VAL}
def add(s, t, code, out):
    if (s, t) in B and code and out and not V.none(out): k = V.K(out); b = B[s, t]; b[k] = min(b.get(k, code), code, key=lambda c: (len(c), c))
P = {t: {} for t in W}; cc = lambda s, t: g["clean_code"](s, W[t])
for f in ("coder_2026.jsonl", "coder_2027.jsonl"):
    for r in J(D / f): P[r["task_id"]].setdefault("c7", []).extend(cc(s, r["task_id"]) for s in r["samples"])
for f, n in (("qwen3_out.jsonl", "q3first"), ("qwen35_out.jsonl", "q35")):
    for r in J(D / f): P[r["id"]][n] = [cc(s, r["id"]) for s in r["texts"]]
fix = {r["id"]: r["texts"][0] for f in ("repair1_out.jsonl", "repair2_out.jsonl") for r in J(D / f)}
for t in W: P[t]["q3"] = [cc(fix[f"{t}|{j}"], t) if f"{t}|{j}" in fix and cc(fix[f"{t}|{j}"], t) else c for j, c in enumerate(P[t].get("q3first", []))]
import orig87
for t, m in orig87.old.items(): P[t] = dict(m)
for s, t in NEED:
    if s != "test": continue
    for n in ("c7", "q3first", "q3", "q35"):
        if len(P[t].get(n, [])) == len(V.TEST[t][n]):
            for c, o in zip(P[t][n], V.TEST[t][n]): add(s, t, c, o)
for path, outs, fixed in [("raw_test_7b.jsonl", "outs_imp_test_7b.json", "test")] + [(f"raw_{m}.jsonl", f"outs_imp_{m}.json", None) for m in ("7b", "q3", "q35")]:
    X = json.load(open(O / f"e241/{outs}"))
    for r in J(O / f"e233/{path}"):
        k = r["id"].split("|"); t = k[-1]; s = fixed or k[-2]; L = X.get(t) if fixed else X.get(s, {}).get(t)
        if (s, t) in B and L and len(L) == len(r["texts"]):
            for x, o in zip(r["texts"], L): add(s, t, F.add_imports(cut(x)), o)
C = json.load(open(O / "e226/codes226.json"))
for s, t in NEED:
    if s in C:
        for k, c in C[s].get(t, {}).items(): B[s, t][k] = min(B[s, t].get(k, c), c, key=lambda c: (len(c), c))
def typed(row, code, i):
    r = json.loads((g["run_in_sandbox"](["-c", g["CALL_RUNNER"], json.dumps([code, row["entry_point"], [row["inputs"][i]]])], **g["LARGE_LIMITS"]).stdout or "{}").splitlines()[0] or "{}"); return r.get("ok")
jobs = []; lost = Counter()
for k, p in PAIRS.items():
    s, t, _ = k.split("|"); d = [i for i, (x, y) in enumerate(zip(p["v87"], p["other"])) if V.K([x]) != V.K([y])]
    for side in ("v87", "other"):
        c = B[s, t].get(V.K(p[side]))
        if c is None: lost[s, side] += 1; continue
        jobs += [(k, side, i, s, t, c) for i in d]
def run(j):
    try: return typed(rows[j[3]][j[4]], j[5], j[2])
    except Exception: return None
outs = list(g["sandbox_pool"].map(run, jobs)); T = {}
for (k, side, i, s, t, c), o in zip(jobs, outs): e = T.setdefault(k, {"v87": {}, "other": {}, "code": {}}); e[side][str(i)] = o; e["code"][side] = c
json.dump(T, open(H / "typed258.json", "w")); print(len(PAIRS), "pairs,", len(jobs), "calls; sides without a program", dict(lost), "| no result again", sum(o is None for o in outs))
