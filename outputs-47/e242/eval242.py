"""E242: scores the veto questions of prep242.py. Verdicts per pair and model: only V87's result contradicts the description (v), only the challenger does (o), both, neither. score = mean over the models of
(share of v - share of o); positive = the description supports the challenger. Rules, fixed before any result (12-23 20:55):
  R1 veto:   the favourite of the plain completions (share >= 0.25) replaces V87's answer if that is not just numbers/booleans and the score is above -0.25 (= no clear contradiction);
  R2 strict: any challenger, any kind of answer, replaces V87's answer if the score is at least +0.5;
  R3:        R1 or R2. Several challengers: the highest score, then the larger plain share.
  R1x, R3x:  the same with the favourites of the plain completions of all three models as challengers (share >= 0.25 in at least one of them; written 12-23 21:00, before any result). They replace R1 / R3
             only if they are right on at least one task more and pass themselves.
Passes (labelled): R1 or R3 with both sets together >= 222 (V87: 219), orig >= 104, style >= 115, and at most 5% of 1,000 shuffles of the scores between the pairs reach the total.
Usage: eval242.py QUESTIONS.jsonl[,QUESTIONS2.jsonl] ANSWERS.jsonl [ANSWERS.jsonl ...]. Written with Claude."""
import json, os, random, re, sys; ARG = [",".join(os.path.abspath(q) for q in p.split(",")) for p in sys.argv[1:]]; sys.argv = sys.argv[:1]; H_ = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(H_, "../e241")); sys.path[:0] = [os.getcwd(), "../v87nb"]
from form241 import *
from collections import Counter
def verdicts(paths):
    """{pair: {file: Counter of v / o / both / neither / none}}"""
    S = {}
    for p in paths:
        for r in map(json.loads, open(p)):
            k, order = r["id"].rsplit("|", 1); c = S.setdefault(k, {}).setdefault(os.path.basename(p), Counter())
            for x in r["texts"]:
                m = re.findall(r"contradicts?\W{0,8}\s*(?:result\s*)?(A|B|both|neither|none)\b", x, re.I); a = m[-1].lower() if m else "none"; c[{"a": "v" if order == "vo" else "o", "b": "o" if order == "vo" else "v", "both": "both", "neither": "neither", "none": "neither" if m else "none"}[a]] += 1
            c["cut"] += sum(r["cut"])
    return S
def score(d):
    x = []
    for c in d.values(): n = sum(c[k] for k in ("v", "o", "both", "neither")); x.append((c["v"] - c["o"]) / n if n else 0.0)
    return sum(x) / len(x)
def choose(pairs, sc, rule, t_veto=-0.25, t_strict=0.5, low=0.25):
    """{set|task: pair that replaces V87's answer}"""
    best = {}
    for k, p in pairs.items():
        if k not in sc: continue
        old = any(x in p["from"] for x in ("plain", "chat", "v88")); share = p["from"].get("plain", 0) if not rule.endswith("x") else max([v for x, v in p["from"].items() if x.startswith("plain")], default=0)
        r1 = share >= low and not p["number"] and sc[k] > t_veto; r2 = sc[k] >= t_strict and (old or rule.endswith("x")); rl = rule.rstrip("x")
        if (rl in ("R1", "R3") and r1) or (rl in ("R2", "R3") and r2): t = k.rsplit("|", 1)[0]; best[t] = max(best.get(t, k), k, key=lambda q: (sc[q], pairs[q]["plain share"]))
    return best
if __name__ == "__main__":
    pairs = {k: v for f in ARG[0].split(",") for k, v in json.load(open(f + ".pairs.json")).items()}; X_ = ("R1x", "R2x", "R3x") if any(not any(x in p["from"] for x in ("plain", "chat", "v88")) for p in pairs.values()) else (); S = verdicts(ARG[1:]); sc = {k: score(d) for k, d in S.items()}; tot = Counter(); [tot.update({(f, x): n}) for d in S.values() for f, c in d.items() for x, n in c.items()]
    for f in sorted({f for f, _ in tot}): print(f, {x: tot[f, x] for x in ("v", "o", "both", "neither", "none", "cut")})
    if next(iter(pairs)).startswith("test"):
        for r in ("R1", "R2", "R3") + X_: print(r, "changes:", " ".join(f"{t.split('|')[1][5:]}({sc[k]:+.2f})" for t, k in sorted(choose(pairs, sc, r).items(), key=lambda x: int(x[0].split("|")[1][5:]))))
        json.dump({r: {t.split("|")[1]: pairs[k]["other"] for t, k in choose(pairs, sc, r).items()} for r in ("R1", "R2", "R3") + X_}, open(ARG[0].split(",")[-1] + ".changes.json", "w")); raise SystemExit
    right = {k: E.R[k.split("|")[0]][k.split("|")[1]] for k in pairs}; side = {k: "other" if V.K(p["other"]) == right[k] else "v87" if V.K(p["v87"]) == right[k] else "neither" for k, p in pairs.items()}; base = {(s, t): V.K(V.answer(E.M[s][t])) == E.R[s][t] for s in SETS for t in E.M[s]}
    def result(sc_, rule, **kw):
        ch = choose(pairs, sc_, rule, **kw); ok = dict(base); [ok.__setitem__(tuple(t.split("|")), side[k] == "other") for t, k in ch.items()]; return ok, ch
    for kind_ in ("not a number", "number"):
        L_ = [k for k in pairs if k in sc and pairs[k]["number"] == (kind_ == "number")]; g = lambda s: [sc[k] for k in L_ if side[k] == s]; a, b = g("other"), g("v87"); auc = sum((x > y) + 0.5 * (x == y) for x in a for y in b) / max(len(a) * len(b), 1); print(f"{kind_}: {len(L_)} pairs, challenger right {len(a)} (mean score {np.mean(a) if a else 0:+.2f}), V87 right {len(b)} ({np.mean(b) if b else 0:+.2f}), neither {len(g('neither'))} | challenger-right pairs score higher in {auc:.0%} of the comparisons")
    print("V87:", {s: sum(v for k, v in base.items() if k[0] == s) for s in SETS}, sum(base.values()))
    for r in ("R1", "R2", "R3") + X_:
        ok, ch = result(sc, r); T = {s: sum(v for k, v in ok.items() if k[0] == s) for s in SETS}; n = sum(T.values()); rnd = random.Random(2026); cnt = 0
        for _ in range(1000): v = list(sc.values()); rnd.shuffle(v); cnt += sum(result(dict(zip(sc, v)), r)[0].values()) >= n
        up, dn = [t for t in ch if ok[tuple(t.split("|"))] and not base[tuple(t.split("|"))]], [t for t in ch if base[tuple(t.split("|"))] and not ok[tuple(t.split("|"))]]; f = lambda L: " ".join(t[0] + t.split("|")[1][5:] for t in L) or "-"
        print(f"{r}: {T['orig']} + {T['style']} = {n} | {len(ch)} answers replaced: better {f(up)} | worse {f(dn)} | shuffled scores reach it {cnt / 10:.1f}%", "| PASSES" if r not in ("R2", "R2x") and n >= 222 and T["orig"] >= 104 and T["style"] >= 115 and cnt <= 50 else "")
    for tv in (-0.5, -0.25, -0.01, 0.1, 0.25): print(f"   sensitivity, R1 with the limit {tv:+.2f}:", sum(result(sc, "R1", t_veto=tv)[0].values()), "| R3:", sum(result(sc, "R3", t_veto=tv)[0].values()))
    for k in sorted(pairs, key=lambda k: (pairs[k]["number"], -sc.get(k, 0))):
        if k in sc and not pairs[k]["number"]: p = pairs[k]; print(f"   {k:20s} {side[k]:7s} score {sc[k]:+.2f} from {p['from']} {p['differs']} |", " ".join(f"{f[:12]}: v{c['v']} o{c['o']} b{c['both']} n{c['neither']}" for f, c in S[k].items()))
