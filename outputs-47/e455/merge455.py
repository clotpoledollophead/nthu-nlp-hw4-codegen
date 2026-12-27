"""Puts the new results of E451 and E452 together for the second round: at most four per short task, in the order E452 (most answers first), E451 (largest share first), without results that were compared before. An experiment whose rule 2 said "stop" gives nothing (last lines of e451/score451.txt and e452/score452.txt).
Usage: merge455.py [a|b] -> new455.json, new455a.json or new455b.json. Generative AI usage: written with help from Claude."""
import json, os, re
import sys
part = sys.argv[1] if len(sys.argv) > 1 else ""  # a: only E451 (12-27 10:20, E452 is slower than planned); b: only E452, without results that were already in part a
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(H); J = lambda f: json.load(open(f"{O}/{f}.json")) if os.path.exists(f"{O}/{f}.json") else {}
text = lambda f: open(f"{O}/{f}").read() if os.path.exists(f"{O}/{f}") else ""
go1 = (re.findall(r"rule 2, new rivals:.*-> (go on|stop)", text("e451/score451.txt")) or ["stop"])[-1] == "go on"; go2 = (re.findall(r"(?m)^-> (go on|stop)", text("e452/score452.txt")) or ["stop"])[-1] == "go on" and part != "a"; go1 = go1 and part != "b"; asked = J("e451/top451") if part == "b" else {}; print("new results of E451:", go1, "| of E452:", go2)
A, top = J("e452/new452") if go2 else {}, J("e451/top451") if go1 else {}; PR = [J(f"e451/programs_{x}") for x in ("file7", "calls7", "train7", "file3", "calls3", "file35", "calls35")]; K = J("e452/keys452"); OUT = {}
for i in sorted(set(A) | set(top)):
    new = [c for r, c in zip(K.get(i, []), A.get(i, {}).get("new", [])) if r not in asked.get(i, [])]; have = set(K.get(i, [])) if go2 else set()
    for r in top.get(i, []):
        codes = [c for P in PR for c in P.get(i, {}).get(r, [])][:6]
        if codes and r not in have: new.append(codes)
    if new: OUT[i] = {"groups": [], "new": new[:4]}
json.dump(OUT, open(f"{H}/new455{part}.json", "w")); print({m: (sum(i.startswith(m + "|") for i in OUT), sum(len(x["new"]) for i, x in OUT.items() if i.startswith(m + "|"))) for m in ("orig", "short2", "test")}, "(tasks, new results)"); print("second round:", "yes" if OUT else "no")
