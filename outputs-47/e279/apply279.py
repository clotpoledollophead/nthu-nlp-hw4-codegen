"""E276 (c) and E279: descriptions in the short wording, no learned weights: V87's answer against the other leading results (pairs265.json: the learned vote's first three results of a disputed task; for tasks on which V87's
programs agree, the results that the plain continuations bring up). S = log-odds of the comparison with the chosen rules (j276.jsonl) + log-odds of the 7B's plain continuations, both limited to 0.02..0.98 and with weight 1 as
in E272; the best challenger with S >= LIMIT (0.5 = odds 3 : 1) replaces V87's answer. The labelled train/dev tasks are only used to count.
Usage: apply279.py OUT.csv [LIMIT] [THINK.jsonl]: prints the labelled count and the changed test answers; THINK = thinking comparison of the same pairs as a third witness. Written with Claude."""
import csv, json, math, os, sys; ARG9 = [os.path.abspath(sys.argv[1]), float(sys.argv[2]) if len(sys.argv) > 2 else 0.5] + [os.path.abspath(a) for a in sys.argv[3:]]; HS = os.path.dirname(os.path.abspath(__file__)); sys.argv = ["x", "/dev/null", "each", "7b,q3,q35"]; sys.path.insert(0, os.path.join(HS, "../e262")); os.chdir(os.path.join(HS, "../e262"))
from apply262 import *
import re as re9
from collections import defaultdict
BE9 = {"MBPP/" + t for t in re9.search(r'BEHIND = \{"MBPP/" \+ t for t in "([\d ]+)"', open(O / "e257/make257.py").read())[1].split()}
def verdicts(path, letters=False):
    D = defaultdict(list)
    for r in map(json.loads, open(path)):
        k, o = r["id"].rsplit("|", 1); sign = 1 if o == "vo" else -1
        for q in r["p"]:
            if letters:
                if q.get("A", 0) + q.get("B", 0): D[k].append((q.get("B", 0) - q.get("A", 0)) / (q.get("A", 0) + q.get("B", 0)) * sign)
            else: D[k].append((q["a"] - q["b"]) * sign)
    return {k: sum(v) / len(v) for k, v in D.items()}
def lo(s, e=0.02): p = min(1 - e, max(e, (1 + s) / 2)); return math.log(p / (1 - p))
share7 = lambda L_, k: sum(V.K(o) == k for o in L_ if o and not V.none(o)) / max(len(L_), 1)
if __name__ == "__main__":
    PAIR9 = json.load(open(O / os.environ.get("PAIRS_FILE", "e281/pairs281.json"))); J9 = {}; [J9.update(verdicts(O / p)) for p in os.environ.get("J_FILES", "e281/reuse.jsonl,e281/j281_test.jsonl,e281/j281_lab.jsonl").split(",")]; T9_ = verdicts(ARG9[2], True) if len(ARG9) > 2 else {}; PL7 = test_plain("7b"); old = L.read(O / "submission-v87.csv"); TQ = json.load(open(O / "e214/tb.jsonl.options.json")); G9 = defaultdict(list)
    for k in PAIR9: G9[tuple(k.split("|")[:2])].append(k)
    def decide(w, t, a87, plain):
        """The best challenger of a task and its score; None if V87's answer was in no comparison."""
        ka, best = V.K(a87), None
        for k in G9.get((w, t), []):
            p = PAIR9[k]; x, y = V.K(p["v87"]), V.K(p["other"])
            if k not in J9 or ka not in (x, y): continue
            c, sign = (p["other"], 1) if ka == x else (p["v87"], -1); z = lo(sign * J9[k]) + lo(share7(plain, V.K(c)) - share7(plain, ka)) + (lo(sign * T9_[k]) if k in T9_ else 0); s = math.tanh(z / 2)
            if best is None or s > best[0]: best = (s, c, sign * J9[k], share7(plain, V.K(c)) - share7(plain, ka), sign * T9_[k] if k in T9_ else None)
        return best
    for lim in sorted({0.25, ARG9[1], 0.75}):
        for s in SETS:
            ok, base, up, dn, no = 0, 0, [], [], 0; up2, dn2 = [], []
            for t, m in E.M[s].items():
                a = V.answer(m); b = V.K(a) == E.R[s][t]; d = decide(s, t, a, RAWS["7b"][s].get(t, [])); no += d is None and (s, t) in G9; n = V.K(d[1]) == E.R[s][t] if d and d[0] >= lim else b; ok += n; base += b; (up if n and not b else dn if b and not n else []).append(t[5:]); 
                if t not in BE9: (up2 if n and not b else dn2 if b and not n else []).append(t[5:])
            print(f"labelled {s}, limit {lim}: {base} -> {ok} (+ {' '.join(up)} | - {' '.join(dn)}); outside the card tasks + {len(up2)} | - {len(dn2)}; V87's answer in no pair: {no}")
    ans, ch = dict(old), []
    for t in OWN:
        d = decide("test", t, old[t], PL7.get(t, []))
        if d and d[0] >= ARG9[1]: ans[t] = d[1]; ch.append((d[0], t, d[2], d[3], d[4], t in TQ))
    ch.sort(reverse=True); print(len({k for w, k in G9 if w == "test"}), "test tasks compared;", len(ch), "answers change (score, judge, plain, thinking):", " ".join(f"{t[5:]}{'' if q else '*'}({s:+.2f},{j:+.2f},{p:+.2f}{'' if h is None else f',{h:+.2f}'})" for s, t, j, p, h, q in ch), "| * = all of V87's programs agreed")
    kn = [t for t in E.KNOWN if t in OWN]; print(f"like V85 on the {len(kn)} affected tasks in this wording:", " ".join(t[5:] for t in kn if V.K(ans[t]) == V.K(V.V85[t])) or "-")
    rows_ = list(csv.DictReader(open(O / "submission-v87.csv")))
    with open(ARG9[0], "w", newline="") as f: x = csv.DictWriter(f, ["task_id", "outputs"], lineterminator="\n"); x.writeheader(); x.writerows({"task_id": r["task_id"], "outputs": json.dumps(ans[r["task_id"]], ensure_ascii=False)} if ans[r["task_id"]] is not old[r["task_id"]] else r for r in rows_)
