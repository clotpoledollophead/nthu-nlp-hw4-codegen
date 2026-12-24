"""E313: scores the rules for the short test descriptions on the blind reading list (verdicts313.json): how many of the decided tasks get a result judged right, better/worse than step 6, separation of the single signals.
Usage: count313.py [ODDS] ["KINDS" ...]; environment TAG. "Y" = every kind that is named (besides Y) must speak for the rival. Only compares whole methods. Written with Claude."""
import os, sys, json, math; A_ = sys.argv[1:]; os.environ.setdefault("TAG", "_v"); sys.argv = ["x"]; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f"{H_}/../v89nb"); from score89 import *
LIST = {t: v for t, v in json.load(open(f"{H_}/verdicts313.json")).items() if v["keys"]}; ALL = dict(C["test"])
def flat(o): return json.dumps(num313(o), sort_keys=True)
num313 = lambda v: float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else [num313(x) for x in v] if isinstance(v, (list, tuple)) else {k: num313(x) for k, x in v.items()} if isinstance(v, dict) else v
first = {}
for k, c in ALL.items():
    if c["own"]: first[k.split("|")[0]] = json.loads(c["old"])
right = lambda t, o: flat(o) in LIST[t]["keys"]
def run(kinds, lim):
    K = kinds.split(); every = "Y" in K; K = [k for k in K if k != "Y"]
    if every: C["test"] = {k: c for k, c in ALL.items() if all((signal(c, x) or 0) > 0 for x in K if x != "U")}
    A = {t: a for t, a in answers("test", K, True, lim)[0].items()}; C["test"] = dict(ALL); return A
def report(name, A):
    out = []
    for label, S in (("all", set(LIST)), ("not seen before", {t for t in LIST if not LIST[t]["seen"]}), ("sure", {t for t in LIST if LIST[t]["sure"]})):
        b, n = {t for t in S if right(t, first[t])}, {t for t in S if right(t, A.get(t, first[t]))}; out.append(f"{label} {len(b)} -> {len(n)} of {len(S)} (+ {short(n - b)} | - {short(b - n)})")
    ch = [t for t in A if t in LIST]; print(f"{name:12} {len(A):2} changed | " + " | ".join(out) + f" | changed without verdict or to another wrong result: {short(t for t in A if t not in LIST or (right(t, first[t]) == right(t, A[t])))}")
if __name__ == "__main__":
    lim = math.log(float(A_[0]) if A_ else 3)
    print("step 6 wrong on:", short(t for t in LIST if not right(t, first[t])), "| of these without a right rival:", short(t for t in LIST if not right(t, first[t]) and not any(flat(json.loads(c["new"])) in LIST[t]["keys"] for k, c in ALL.items() if k.split("|")[0] == t)))
    for k in ("J", "W", "P", "T", "C", "H"):
        a, b = [], []
        for key, c in ALL.items():
            t = key.split("|")[0]
            if not c["own"] or t not in LIST or (s := signal(c, k)) is None: continue
            n, o = right(t, json.loads(c["new"])), right(t, json.loads(c["old"]))
            if n and not o: a.append(s)
            elif o and not n: b.append(s)
        if a and b: print(f"{k}: separation {sum((x > y) + (x == y) / 2 for x in a for y in b) / len(a) / len(b):.3f} ({len(a)} right rivals, {len(b)} wrong)")
    for kinds in A_[1:] or ["J P T U", "J", "P", "J P", "J P T", "J P C", "J T"]: report(kinds, run(kinds, lim))
