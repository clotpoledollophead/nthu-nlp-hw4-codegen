"""E393: the plain evidence as the mean of two families of prompts, with solved examples (the own form of step 8, or the mean of several forms with examples) and without (header, page, recite, middle, cpp), instead of the plain mean of the six forms.
Prints for the present rule (every kind of evidence agrees, 3:1) what changes on the practice set, the labelled tasks and the test. Usage: [DROP=...] families393.py NAME=WEIGHT:SETTING[+SETTING...] [...]; SETTING "own" is the present one, others are joined from v89nb/cache/comp_MODE_wSETTING.json. Written with Claude."""
import contextlib, io, json, os, sys; ARGF = sys.argv[1:]; HF = os.path.dirname(os.path.abspath(__file__)); OF = os.path.dirname(HF); os.environ["MEAN"] = "1"; sys.argv = ["choose369.py", "_s8", "_s8", "_s8", "page", "header", "recite", "middle", "cpp"]
src = open(f"{OF}/e369/choose369.py").read().split("OUT = {c:")[0].replace("os.path.abspath(__file__)", repr(f"{OF}/e369/choose369.py"))
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, "choose369", "exec"), globals())
ZERO = ["page", "header", "recite", "middle", "cpp"]; NOWF = NOW
def load(f):
    r = {}
    for m, tag in TAGS.items():
        p = f"{OF}/v89nb/cache/comp_{m}_w{f}.json"; r[m] = {(k.split("|")[0], c["new"], c["old"]): c.get("ps") for k, c in json.load(open(p)).items()} if os.path.exists(p) else {}
    return r
PLAIN = {}; W0 = float(os.environ.get("PRIOR", 0.31))
for a in ARGF:
    n, rest = a.split("="); w, sets = rest.split(":"); sets = sets.split("+"); J_ = {f: load(f) for f in sets if f != "own"}
    def memory(c, form, w=float(w), sets=sets, J_=J_):
        m, key_ = c["_m"], c["_k"]; few = [signal(c, "P") if f == "own" else J_[f][m].get(key_) for f in sets]; few = [x for x in few if x is not None]; zero = [c.get(f"m_{f}") for f in ZERO]
        return None if not few or any(x is None for x in zero) else w * sum(few) / len(few) + (1 - w) * sum(zero) / len(zero)
    for m in D:
        for k, c in D[m].items(): c["_m"], c["_k"] = m, (k.split("|")[0], c["new"], c["old"])
    globals()["memory"] = memory; f = lambda d, v: sum(x == v for x in d.values()); word = lambda r: " ".join(("+" if x > 0 else "-" if x < 0 else "o") + t[5:] + ("r" if t in BE else "") for t, x in sorted(r.items(), key=lambda y: (-y[1], int(y[0][5:]))))
    s2, og = outcome("short2", NOWF), outcome("orig", NOWF); clean = {t: x for t, x in og.items() if t not in BE}; score = W0 * (f(s2, 1) + f(clean, 1)) - f(s2, -1) - f(clean, -1); te = changes("test", NOWF)
    print(f"{n:16} practice +{f(s2, 1)} -{f(s2, -1)} | labelled +{f(clean, 1)} -{f(clean, -1)} | score {score:+.2f} | {word(s2)} || {word(og)} || test {' '.join(sorted((t[5:] for t in te), key=int))}")
