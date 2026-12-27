"""Score of a second round for exact descriptions (E440: TAG=_h40, E442: TAG=_f442) by the rules written before the outputs, and the test answers that would differ from version 101 (listed only if the rule passes). Env PX=1: the plain evidence of the exact descriptions is the mean of plain and Coder-7B's three new forms (E442).
Usage: TAG=_h40 changed.py. Generative AI usage: written with help from Claude."""
import json, os, sys
H0 = os.path.dirname(os.path.abspath(__file__)); O0 = os.path.dirname(H0); TAG0 = os.environ["TAG"]; sys.argv = ["x"]; sys.path.insert(0, f"{O0}/v89nb")
from score89 import *
key_ = lambda v: V.K(json.loads(v)); K = "J P R T G".split(); B = {m: json.load(open(f"{O0}/v89nb/cache/comp_{m}_v101.json")) for m in ("test", "style")}; D = L["style"]
if os.environ.get("PX"):
    G = json.load(open(f"{O0}/e442/new442.json"))
    for m in ("test", "style"):
        for k, c in C[m].items():
            g = G.get(f"{m}|{k.split('|')[0]}")
            if g and not c["own"]: c["plain"] = (c["plain"] + sum(s.get(key_(c["new"]), 0) - s.get(key_(c["old"]), 0) for s in g["groups"])) / (1 + len(g["groups"]))
new = {m: [k for k, c in C[m].items() if not c["own"] and (k.split("|")[0], c["new"]) not in {(q.split("|")[0], x["new"]) for q, x in B[m].items()}] for m in ("test", "style")}; print("new comparisons:", {m: len(v) for m, v in new.items()}, "| on tasks where all programs agreed:", {m: sum(bool(C[m][k].get("agreed")) for k in v) for m, v in new.items()})
def now(cs, m, own):
    global C
    keep = C[m]; C[m] = cs; A, _ = answers(m, K, own); C[m] = keep; return A
A0, A1 = now(B["test"], "test", False), now(C["test"], "test", False); S0, S1 = now(B["style"], "style", None), now(C["style"], "style", None); ref = {t: V.K(x["ref"]) for t, x in D.items()}
s0, s1 = ({t for t, x in D.items() if V.K(S.get(t, x["answer"])) == ref[t]} for S in (S0, S1)); r0, r1 = ({t for t in READ if V.K(A.get(t, old[t])) in OK[t]} for A in (A0, A1)); print(f"labelled {len(s0)} -> {len(s1)} (+ {short(s1 - s0)} | - {short(s0 - s1)}); reading list {len(r0)} -> {len(r1)} (- {short(r0 - r1)})")
for k in new["style"]:
    c = C["style"][k]; t = k.split("|")[0]; kind = "RIGHT" if key_(c["new"]) == ref[t] else "loses a right answer" if key_(c["old"]) == ref[t] else "both wrong"; print(f"   {t[5:]:>4} {kind:20}", {x: round(s, 2) for x in "JPRT" if (s := signal(c, x)) is not None}, f"sum {total(c, K):+.2f}", "agreed" if c.get("agreed") else "")
up, down = s1 - s0, s0 - s1; good = not down and len(r1) >= len(r0) if TAG0.startswith("_h") else len(up) - len(down) >= 1 and len(down) <= 1 and len(r1) >= len(r0)
ch = {t for t in set(A0) | set(A1) if V.K(A0.get(t, old[t])) != V.K(A1.get(t, old[t]))}; print(f"{len(ch)} exact test answers would differ from version 101 ->", "PASSED, read blind: " + short(ch) if good else "failed")
if good: json.dump({t: A1.get(t, old[t]) for t in ch}, open(f"{H0}/changes{TAG0}{'_px' if os.environ.get('PX') else ''}.json", "w"))
