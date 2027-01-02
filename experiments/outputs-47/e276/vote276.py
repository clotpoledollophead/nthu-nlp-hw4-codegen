"""E276, step 2: the learned vote for descriptions in the short wording with one more column: how a result does against the other leading results in the comparison with the chosen rules (ask276.py). Columns as in E262 (square roots
of the shares of the 7B, Qwen3-8B after and before self-repair, Qwen3.5-9B; one column per model with its plain continuations; option letters), plus "judge" = mean log-odds of the result in its comparisons, limited to
+-LIM; a result that was not compared gets the lowest value. The weights are fitted on the labelled train/dev tasks (both wordings, L2 as in E262, 0.05 for the judge like the letters); the check leaves out one task at a time.
Usage: vote276.py [OUT.csv]: prints the labelled check with and without the judge, then the changed test answers. Written with Claude."""
import csv, json, math, os, sys; OUTJ = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else None; HK = os.path.dirname(os.path.abspath(__file__)); sys.argv = ["x", "/dev/null", "each", "7b,q3,q35"]; sys.path.insert(0, os.path.join(HK, "../e262")); os.chdir(os.path.join(HK, "../e262"))
from apply262 import *
from collections import defaultdict
LIM = 3.0; PAIR = json.load(open(O / os.environ.get("PAIRS_FILE", "e281/pairs281.json"))); SC = defaultdict(list)
for r in (json.loads(l) for p in os.environ.get("J_FILES", "e281/reuse.jsonl,e281/j281_test.jsonl,e281/j281_lab.jsonl").split(",") for l in open(O / p)): k, o = r["id"].rsplit("|", 1); SC[k].extend((q["a"] - q["b"]) * (1 if o == "vo" else -1) for q in r["p"])
def judged():
    """{(set, task): {result: mean log-odds against the other compared results}}"""
    D = defaultdict(lambda: defaultdict(list))
    for k, v in SC.items():
        w, t, _ = k.split("|"); s = sum(v) / len(v); p = min(0.95, max(0.05, (1 + s) / 2)); z = math.log(p / (1 - p)); D[w, t][V.K(PAIR[k]["other"])].append(z); D[w, t][V.K(PAIR[k]["v87"])].append(-z)
    return {x: {k: sum(v) / len(v) for k, v in d.items()} for x, d in D.items()}
JD = judged(); LT = average([LET[m]["many_MS"] for m in ("7b", "q3", "q35")])
def columns(keys, votes, plains, letters, jd, use):
    top = max(letters.values(), default=0); X = [[b.get(k, 0) ** 0.5 for k in keys] for b in votes + plains] + [[max(letters.get(k, -99) - top, -5.0) for k in keys]]
    if use: low = min(jd.values(), default=0.0); X.append([jd.get(k, min(low, -LIM) if jd else 0.0) for k in keys])
    return np.array(X).T
def run(use):
    R = {}
    for s in C.OPT:
        for t, q in C.OPT[s].items(): keys = [V.K(o) for o in q["options"]]; R[s, t] = keys, columns(keys, list(base(s, t).values())[:4], [shares(RAWS[m][s].get(t, []), max(len(RAWS[m][s].get(t, [])), 1)) for m in FULL], LT.get((s, t), {}), JD.get((s, t), {}), use), keys.index(C.RIGHT[s][t]) if C.RIGHT[s][t] in keys else None
    lab = {k: v[1:] for k, v in R.items() if k[0] in SETS and v[2] is not None}; pen = [1.0] * 7 + [0.05] + [0.05] * use; ok, loss = {}, {}
    for t in {t for _, t in lab}:
        w = fit2([v for k, v in lab.items() if k[1] != t], pen)[0]
        for s in SETS:
            if (s, t) in lab: ok[s, t] = int(np.argmax(lab[s, t][0] @ w)) == lab[s, t][1]; loss[s, t] = nll(*lab[s, t], w)
    return fit2(list(lab.values()), pen)[0], ok, loss
if __name__ == "__main__":
    b87 = {(s, t): V.K(V.answer(E.M[s][t])) == E.R[s][t] for s in SETS for t in E.M[s]}; H6 = {}
    src = open(O / "e257/cards257.py").read(); import re as re_; BEH = set()
    try: sys.path.insert(0, str(O / "e257")); from cards257 import FIT2 as FT; BEH = {"MBPP/" + t for t in FT}
    except Exception as e: print("no list of the tasks behind the card examples:", e)
    for use in (False, True):
        w, ok, loss = run(use); H6[use] = w, ok, loss; line = []
        for s in SETS:
            full = {t: ok.get((s, t), b87[s, t] if t not in C.OPT[s] else False) for (x, t) in b87 if x == s}; up, dn = sorted(t[5:] for t in full if full[t] and not b87[s, t]), sorted(t[5:] for t in full if b87[s, t] and not full[t]); n = [t for t in full if t not in BEH]
            line.append(f"{s}: V87 {sum(v for (x, _), v in b87.items() if x == s)} -> {sum(full.values())} (+ {' '.join(up)} | - {' '.join(dn)}); without the {len(BEH)} card tasks {sum(b87[s, t] for t in n)} -> {sum(full[t] for t in n)} of {len(n)}")
        print("WITH the comparison" if use else "without the comparison", "| weights", w.round(2).tolist(), "| loss", round(float(np.mean(list(loss.values()))), 3)); print("   " + "\n   ".join(line))
    TQ = json.load(open(O / "e214/tb.jsonl.options.json")); PL = {m: test_plain(m) for m in FULL}; LS = [A1.letters(O / f"e231/MS_test_{m}.jsonl", "many_MS", TQ) for m in FULL]; old = L.read(O / "submission-v87.csv")
    for use in (False, True):
        w, ans, change = H6[use][0], dict(old), []
        for t, q in TQ.items():
            if t not in OWN: continue
            keys = [V.K(o) for o in q["options"]]; m = V.TEST[t]; X = columns(keys, [shares(m["c7"], max(len(m["c7"]), 1)), *(shares(m[n], 4) for n in ("q3", "q3first", "q35"))], [shares(PL[n][t], max(len(PL[n][t]), 1)) for n in FULL], {k: float(np.mean([s[t].get(k, -99) for s in LS])) for k in {k for s in LS for k in s[t]}}, JD.get(("test", t), {}), use)
            z = X @ w; p = np.exp(z - z.max()); p /= p.sum(); i = int(np.argmax(z)); ko = V.K(old[t])
            if keys[i] != ko: ans[t] = q["options"][i]; change.append((float(p[i]), float(p[keys.index(ko)]) if ko in keys else 0.0, t))
        kn = [t for t in E.KNOWN if t in OWN]; print("WITH" if use else "without", "the comparison:", len(change), "test answers differ from V87:", " ".join(f"{t[5:]}({p:.2f}/{q:.2f})" for p, q, t in sorted(change, reverse=True)), "| like V85 on", sum(V.K(ans[t]) == V.K(V.V85[t]) for t in kn), "of", len(kn))
        if use and OUTJ:
            rows_ = list(csv.DictReader(open(O / "submission-v87.csv")))
            with open(OUTJ, "w", newline="") as f: x = csv.DictWriter(f, ["task_id", "outputs"], lineterminator="\n"); x.writeheader(); x.writerows({"task_id": r["task_id"], "outputs": json.dumps(ans[r["task_id"]], ensure_ascii=False)} if ans[r["task_id"]] is not old[r["task_id"]] else r for r in rows_)
