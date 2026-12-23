"""E254: scores of the comparison from verdict probabilities (judge254.py). Score of a pair = mean over all answers of P(only V87's result contradicts) - P(only the challenger contradicts). V87's answer is replaced by
the challenger with the highest score if that score is at least 0.25 (the limit of E242c, unchanged). Test: blind reading list, only the rewritten tasks; labelled: right answers.
Usage: eval254.py test|lab PAIRS.json[,PAIRS.json] VERDICTS.jsonl[,VERDICTS.jsonl] ... (several files = several versions, scored one after another and averaged). Written with Claude."""
import os, sys; PART4 = sys.argv[1]; PA = [os.path.abspath(p) for p in sys.argv[2].split(",")]; AN = [[os.path.abspath(p) for p in a.split(",")] for a in sys.argv[3:]]; sys.argv = sys.argv[:1]; H4 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H4, "../e248")); from eval248 import *
PR = {k: v for p in PA for k, v in json.load(open(p)).items()}; SC = []; sure = []
for files in AN:
    T = {}
    for p in files:
        for r in map(json.loads, open(p)):
            k, order = r["id"].rsplit("|", 1)
            for q in r["p"]: T.setdefault(k, []).append((q["a"] - q["b"]) * (1 if order == "vo" else -1)); sure.append(sum(q.values()))
    SC.append({k: sum(v) / len(v) for k, v in T.items() if k in PR})
print(f"probability on the four verdict words: mean {sum(sure) / len(sure):.3f}, below 0.5 in {sum(x < .5 for x in sure)} of {len(sure)} answers")
lm = json.load(open(f"{O8}/e247/split247lm.json")); num4 = lambda L: " ".join(sorted((t.split("/")[-1] for t in L), key=int)) or "-"; old4 = read(f"{O8}/submission-v87.csv"); REF4 = {t: V.K(json.loads(v) if isinstance(v, str) else v) for t, v in json.load(open(f"{O8}/e209/ref.json")).items()}
def pick(sc, lim):
    best = {}
    for k, s in sc.items():
        t = k.rsplit("|", 1)[0]
        if s >= lim and (t not in best or s > sc[best[t]]): best[t] = k
    return best
names = [os.path.basename(a[0])[:-6] for a in AN] + (["mean"] if len(SC) > 1 else []); SC += [{k: sum(s[k] for s in SC) / len(SC) for k in set.intersection(*map(set, SC))}] if len(SC) > 1 else []
for name, sc in zip(names, SC):
    print(f"== {name}: {len(sc)} pairs"); OUT4 = {}
    if PART4 == "test":
        side = {k: (V.K(PR[k]["v87"]) in OK[t], V.K(PR[k]["other"]) in OK[t]) for k in sc if (t := k.split("|")[1]) in OK and OK[t]}; a = [sc[k] for k, s in side.items() if s == (False, True)]; b = [sc[k] for k, s in side.items() if s == (True, False)]; base = right(old4)
        print(f"   challenger right {len(a)} pairs, mean {sum(a) / max(len(a), 1):+.2f}; V87 right {len(b)}, mean {sum(b) / max(len(b), 1):+.2f}; separation {sum((x > y) + .5 * (x == y) for x in a for y in b) / max(len(a) * len(b), 1):.3f}")
        for lim in (0.0, 0.1, 0.25, 0.4, 0.5):
            ch = {k.split("|")[1]: PR[k]["other"] for t, k in pick(sc, lim).items() if lm["test"][k.split("|")[1]] < lm["cut"]}; n = right({**old4, **ch}); up, dn = n - base, base - n; OUT4[str(lim)] = ch
            print(f"   score >= {lim}: {len(ch)} changes | reading {len(base)} -> {len(n)}: better {num4(up)} | worse {num4(dn)} | other {num4(t for t in ch if t not in up and t not in dn)}", "| PASSES" if lim == 0.25 and len(n) >= len(base) + 4 and 3 * len(dn) <= len(up) else "")
        json.dump(OUT4, open(f"{H4}/changes254_{name}.json", "w")); print("   right challengers:", " ".join(f"{k.split('/')[1]}({sc[k]:+.2f})" for k, s in side.items() if s == (False, True)))
    else:
        for s in ("style", "orig"):
            M_ = {"style": V.VAL}.get(s) or json.load(open(f"{O8}/e221/pool221.json")); base = {t for t in M_ if V.K(V.answer(M_[t])) == REF4[t]}
            for lim in (0.1, 0.25, 0.5):
                ch = {k.split("|")[1]: PR[k]["other"] for t, k in pick({k: v for k, v in sc.items() if k.startswith(s + "|")}, lim).items()}; n = {t for t in M_ if V.K(ch.get(t, V.answer(M_[t]))) == REF4[t]}; print(f"   {s}, score >= {lim}: {len(ch)} changes, right {len(base)} -> {len(n)}: better {num4(n - base)} | worse {num4(base - n)}")
