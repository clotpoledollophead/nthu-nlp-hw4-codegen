"""E95 analysis: disagreement-guided regeneration (gen44.py), paired with V21 over 300 draws.
Each draw = V21's candidates (each model's greedy answer + 8 samples). On the tasks gen44 flagged (low agreement in each
model's first run), the rules add candidates after V21's (so V21's win ties):
  v21                 plain vote
  +orig 8+8           control: 8 more samples per model with the V21 prompt (more samples, no note)
  +note 8+8           8 samples per model written with the disagreement note
  +note 9+9           the same plus each model's greedy answer with the note
  note only           the flagged tasks vote only on the 18 answers written with the note
Usage: ana44.py orig|rwA|rwD"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, random, statistics, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, "/home/S115065538/nthu-nlp-hw4-codegen/outputs-30")
import sel30 as S

ST = sys.argv[1]; OUT = Path("/home/S115065538/nthu-nlp-hw4-codegen/outputs-44")
BAD_RWD = {"MBPP/574", "MBPP/796", "MBPP/782", "MBPP/787"}
SEED, C7 = "seed-coder-8b", "coder-7b"
sets = lambda m: [f"{m}-{ST}-s{k}" for k in range(8) if (S.O21 / f"results-21_{m}-{ST}-s{k}.json").exists()]
base = S.build_pools(S.SEED_T1, S.C7_T1) if ST == "orig" else S.build_pools(sets(SEED), sets(C7))
fb = json.loads((OUT / f"feedback44_{ST}.json").read_text())
new = {m: {x["task_id"]: x for x in map(json.loads, open(OUT / f"raw-44_{M}-{ST}.jsonl"))} for m, M in (("s", SEED), ("c", C7))}
EC = OUT / f"ana44_exec_{ST}.json"
cache = json.loads(EC.read_text()) if EC.exists() else {}
tasks = [t for t in base if not (ST == "rwD" and t in BAD_RWD)]

note = {}
for t in fb:
    if t not in tasks:
        continue
    r = S.BY_ID[t]; inputs = S.g["assert_inputs"](r) or []
    items = [(m, True, new[m][t]["greedy"][0]) for m in "sc"] + [(m, False, a) for m in "sc" for a in new[m][t]["samples"]]
    codes = [S.g["clean_code"](a, r) for _, _, a in items]
    todo = [c for c in dict.fromkeys(codes) if f"{t}\n{c}" not in cache]
    if todo:
        _, outs = S.g["run_candidates"](dict(r, inputs=inputs), todo)
        for c, o in zip(todo, outs):
            cache[f"{t}\n{c}"] = [json.dumps(S.g["canonical"](o), sort_keys=True) if o else None, S.g["passes_dev"](r, c)]
    cands = []
    for (m, gr, _), c in zip(items, codes):
        o, ok = cache[f"{t}\n{c}"]
        cands.append((m, gr, o, tuple(json.dumps(v, sort_keys=True) for v in json.loads(o)) if o else None, ok))
    note[t] = cands
EC.write_text(json.dumps(cache))
corr = {t: S.correct_outputs(base[t]) | (S.correct_outputs(dict(cands=note[t])) if t in note else set()) for t in tasks}

RULES = ["v21", "+orig 8+8", "+note 8+8", "+note 9+9", "note only"]
rng = random.Random(2026); res = {k: [] for k in RULES}; per = {k: Counter() for k in RULES}
for _ in range(300):
    tot = Counter()
    for t in tasks:
        c = base[t]["cands"]
        gs = [x for x in c if x[1]]
        ss = rng.sample([x for x in c if not x[1] and x[0] == "s"], 16)
        cs = rng.sample([x for x in c if not x[1] and x[0] == "c"], 16)
        d = gs + ss[:8] + cs[:8]
        sets_ = {k: d for k in RULES}
        if t in note:
            n = note[t]; ng = [x for x in n if x[1]]; ns = [x for x in n if not x[1]]
            sets_["+orig 8+8"] = d + ss[8:] + cs[8:]
            sets_["+note 8+8"] = d + ns
            sets_["+note 9+9"] = d + ng + ns
            sets_["note only"] = ng + ns
        for k, cands in sets_.items():
            if not base[t]["inputs"]:
                ok = cands[0][4]
            else:
                o = S.pick(cands); ok = cands[0][4] if o is None else o in corr[t]
            tot[k] += ok; per[k][t] += ok
    for k in RULES:
        res[k].append(tot[k])

flag = [t for t in tasks if t in note]
cov = lambda cands: any(x[4] for x in cands)
L = [f"E95 disagreement note, set {ST}: {len(tasks)} tasks, {len(flag)} flagged, 300 paired draws; "
     f"flagged tasks with a correct answer among the 18 note answers: {sum(cov(note[t]) for t in flag)}, "
     f"in the whole original pool: {sum(cov(base[t]['cands']) for t in flag)}; "
     f"note answers correct: {sum(x[4] for t in flag for x in note[t])}/{18 * len(flag)}"]
L.append(f"{'rule':14s} {'mean':>7s} {'vs v21':>7s} {'se':>5s} {'+/-':>8s}")
for k in RULES:
    d = [x - y for x, y in zip(res[k], res["v21"])]
    se = statistics.pstdev([(per[k][t] - per["v21"][t]) / 300 for t in tasks]) * len(tasks) ** .5
    L.append(f"{k:14s} {statistics.mean(res[k]):7.2f} {statistics.mean(d):+7.2f} {se:5.2f} "
             f"{sum(x > 0 for x in d):3d}/{sum(x < 0 for x in d):<4d}")
    moved = sorted(((per[k][t] - per["v21"][t]) / 300, t) for t in tasks if per[k][t] != per["v21"][t])
    if k != "v21" and moved:
        L.append("    tasks: " + ", ".join(f"{t} {gn:+.2f}" for gn, t in moved if abs(gn) >= 0.1))
print("\n".join(L)); (OUT / f"ana44_{ST}.log").write_text("\n".join(L) + "\n")
