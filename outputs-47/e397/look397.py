"""E397, analysis: precise descriptions. Do the plain programs written from the SHORT sentence of the same task (six prompt forms; labelled tasks: the author's own sentence, test tasks: the short sentence that Qwen3.5-9B wrote for the practice set) favour another result than version 98's answer? For the labelled tasks ("style") with the reference: is that other result right?
Usage: look397.py [BORDER]. Written with Claude."""
import os, sys, json; B = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0; H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7); __file__ = f"{O7}/e396/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\":")[0], "count396", "exec"), globals())
SH = {m: json.load(open(f"{H7}/shares_{m}.json")) for m in ("short2", "orig", "style", "test") if os.path.exists(f"{H7}/shares_{m}.json")}
def mean(fs):
    r = {}
    for f in fs:
        for k, v in f.items(): r[k] = r.get(k, 0) + v / len(fs)
    return r
def table(exact, short, ref):
    out = []
    for t in SH[exact]:
        if t not in SH[short]: continue
        now = SH[exact][t]["now"]; s = mean(SH[short][t]["forms"]); e = mean(SH[exact][t]["forms"]); best = max(s, key=s.get, default=None)
        if best is None or best == now: out.append((t, 0, now, now, s, e)); continue
        out.append((t, s[best] - s.get(now, 0), best, now, s, e))
    return out
if __name__ == "__main__":
    T = table("style", "orig", True); k = lambda t: V.K(L["style"][t]["ref"]); D9 = [r for r in T if r[1] > B]
    ok = lambda r: V.K(json.loads(r[3])) == k(r[0]) if r[3] else False
    print(len(T), "precise labelled tasks; version 98 right in", sum(ok(r) for r in T), "| short programs' top result differs:", len(D9), "| the other result right:", sum(V.K(json.loads(r[2])) == k(r[0]) for r in D9), "| V98 right:", sum(ok(r) for r in D9))
    for r in sorted(D9, key=lambda r: -r[1]): print(f"  {r[0][5:]:4} lead {r[1]:.2f} (short: other {r[4].get(r[2], 0):.2f}, now {r[4].get(r[3], 0):.2f}; precise: other {r[5].get(r[2], 0):.2f}, now {r[5].get(r[3], 0):.2f})", "OTHER RIGHT" if V.K(json.loads(r[2])) == k(r[0]) else "now right" if ok(r) else "both wrong")
    print("V98 wrong:", " ".join(r[0][5:] for r in T if not ok(r)))
    own = {k.split("|")[0] for k, c in json.load(open(f"{O7}/v89nb/cache/comp_test_v98.json")).items() if c["own"]}
    T = [r for r in table("test", "short2", False)]; D9 = [r for r in T if r[1] > B]; print(len(T), "precise test tasks with a short sentence | the short programs' top result differs:", len(D9))
    for r in sorted(D9, key=lambda r: -r[1]): print(f"  {r[0][5:]:4} lead {r[1]:.2f} (short: other {r[4].get(r[2], 0):.2f}, now {r[4].get(r[3], 0):.2f}; precise: other {r[5].get(r[2], 0):.2f}, now {r[5].get(r[3], 0):.2f})")
