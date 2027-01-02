"""E242c: V87's answer is replaced by the challenger with the highest score if that score is at least 0.25. Score = mean of Qwen3.5-9B's verdicts over both orders (+1 only V87's result contradicts the description,
-1 only the challenger does, 0 both / neither), short answers without hidden reasoning. The limit 0.25 was fixed 12-23 22:10 after the first 73 pairs (V87-right pairs: all 52 at or below 0) and before the other 302.
Usage: eval242c.py test|lab PAIRS.json[,PAIRS.json] ANSWERS.jsonl[,ANSWERS.jsonl] [second model's ANSWERS,...]. Written with Claude."""
import os, sys; PART2 = sys.argv[1]; PA = [os.path.abspath(p) for p in sys.argv[2].split(",")]; AN = [[os.path.abspath(p) for p in a.split(",")] for a in sys.argv[3:]]; sys.argv = sys.argv[:1]; H2 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H2, "../e248")); from eval248 import *
import re
def verdict(x): m = re.findall(r"contradicts?\W{0,8}\s*(?:result\s*)?(A|B|both|neither|none)\b", x, re.I); return m[-1].lower() if m else None
PR = {k: v for p in PA for k, v in json.load(open(p)).items()}; SC = []
for files in AN:
    T = {}
    for p in files:
        for r in map(json.loads, open(p)):
            k, order = r["id"].rsplit("|", 1)
            for x in r["texts"]: v = verdict(x); T.setdefault(k, []).append(0 if v in (None, "both", "neither", "none") else (1 if (v == "a") == (order == "vo") else -1))
    SC.append({k: sum(v) / len(v) for k, v in T.items() if k in PR})
lm = json.load(open(f"{O8}/e247/split247lm.json")); num2 = lambda L: " ".join(sorted((t.split("/")[-1] for t in L), key=int)) or "-"; old2 = read(f"{O8}/submission-v87.csv"); REF2 = {t: V.K(json.loads(v) if isinstance(v, str) else v) for t, v in json.load(open(f"{O8}/e209/ref.json")).items()}
def pick(sc, lim):
    best = {}
    for k, s in sc.items():
        t = k.rsplit("|", 1)[0]
        if s >= lim and (t not in best or s > sc[best[t]]): best[t] = k
    return best
for name, sc in [(os.path.basename(a[0])[:-6], s) for a, s in zip(AN, SC)] + ([("mean of the models", {k: sum(s[k] for s in SC) / len(SC) for k in set.intersection(*map(set, SC))})] if len(SC) > 1 else []):
    print(f"== {name}: {len(sc)} pairs"); OUT2 = {}
    if PART2 == "test":
        side = {k: (V.K(PR[k]["v87"]) in OK[t], V.K(PR[k]["other"]) in OK[t]) for k in sc if (t := k.split("|")[1]) in OK and OK[t]}; a = [sc[k] for k, s in side.items() if s == (False, True)]; b = [sc[k] for k, s in side.items() if s == (True, False)]
        print(f"   challenger right {len(a)} pairs, mean {sum(a) / max(len(a), 1):+.2f}; V87 right {len(b)}, mean {sum(b) / max(len(b), 1):+.2f}; separation {sum((x > y) + .5 * (x == y) for x in a for y in b) / max(len(a) * len(b), 1):.2f}")
        base = right(old2)
        for lim in (0.01, 0.25, 0.5, 0.75):
            ch = {k.split("|")[1]: PR[k]["other"] for t, k in pick(sc, lim).items() if lm["test"][k.split("|")[1]] < lm["cut"]}; n = right({**old2, **ch}); up, dn = n - base, base - n; OUT2[str(lim)] = ch
            print(f"   score >= {lim}: {len(ch)} changes | reading {len(base)} -> {len(n)}: better {num2(up)} | worse {num2(dn)} | other {num2(t for t in ch if t not in up and t not in dn)}", "| PASSES" if len(n) >= len(base) + 4 and 3 * len(dn) <= len(up) else "")
        json.dump(OUT2, open(f"{H2}/changes242c_{name.split()[0]}.json", "w")); print("   right challengers:", " ".join(f"{k.split('/')[1]}({sc[k]:+.2f})" for k, s in side.items() if s == (False, True)))
    else:
        for s in ("style", "orig"):
            M_ = {"style": V.VAL}.get(s) or json.load(open(f"{O8}/e221/pool221.json")); base = {t for t in M_ if V.K(V.answer(M_[t])) == REF2[t]}
            for lim in (0.25, 0.5):
                ch = {k.split("|")[1]: PR[k]["other"] for t, k in pick({k: v for k, v in sc.items() if k.startswith(s + "|")}, lim).items()}; n = {t for t in M_ if V.K(ch.get(t, V.answer(M_[t]))) == REF2[t]}; print(f"   {s}, score >= {lim}: {len(ch)} changes, right {len(base)} -> {len(n)}: better {num2(n - base)} | worse {num2(base - n)}")
