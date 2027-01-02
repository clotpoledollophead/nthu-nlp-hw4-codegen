"""E183: gentler precision prompting, "add" form: on routed tasks (precise_router.detect) the routed candidates
(raw-21_{TAG}-{sc,c7}-s{seed}.jsonl) are appended to the 53c pool with vote weight W; other tasks keep 53c exactly.
Missing routed files for a model/seed are skipped. Usage: TAG=e180 e183add47.py SEED ..."""
# Generative AI usage: written with help from Claude (Anthropic).
import sys, os, json
MYSEEDS = [int(a) for a in sys.argv[1:]]; sys.argv = sys.argv[:1]
exec(open("/home/S115065538/nthu-nlp-hw4-codegen/outputs-47/e176grid47.py").read().split("BASE = (")[0])
sys.path.insert(0, "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47"); from precise_router import detect
TAG = os.environ.get("TAG", "e180")
ROUTED = {t for t, r in rows.items() if detect(r["prompt"].split("\n\nImplement")[0])}
def prep(s, W, models):
    sc, c7 = load(R21 / f"raw-21_v21t-sc-s{s}.jsonl"), load(R21 / f"raw-21_v21t-c7-s{s}.jsonl")
    new = {m: load(R21 / f"raw-21_{TAG}-{m}-s{s}.jsonl") for m in models if (R21 / f"raw-21_{TAG}-{m}-s{s}.jsonl").exists()}
    out = {}
    for tid, row in rows.items():
        texts = sc[tid]["greedy"] + c7[tid]["greedy"] + sc[tid]["samples"] + c7[tid]["samples"]
        ws = [1.0] * len(texts)
        if tid in ROUTED:
            for m, d in new.items():
                extra = d[tid]["greedy"] + d[tid]["samples"]; texts += extra; ws += [W] * len(extra)
        codes, outs = g["run_candidates"](row, texts)
        p = PRED[tid]; cl = {}
        for i, o in enumerate(outs):
            if not o: continue
            w = ws[i] * (0.1 if degen(row, o, "both") else 0.5 if 0 < sum(v is None for v in o) < len(o) else 1.0)
            k = k1(o)
            if k not in cl: cl[k] = [i, 0.0, sum(x is not None and kb(v) == x for v, x in zip(o, p))]
            cl[k][1] += w
        if not cl: out[tid] = bool(g["passes_dev"](row, codes[0])); continue
        best = max(cl.values(), key=lambda c: (c[1] + 2 * c[2], -c[0]))
        out[tid] = bool(g["passes_dev"](row, codes[best[0]]))
    return out, set(new)
print("routed offline tasks:", len(ROUTED))
for models in (("c7",), ("sc", "c7")):
    for W in (0.25, 0.5, 1.0):
        v, b, used = [], [], []
        for s in MYSEEDS:
            o, u = prep(s, W, models); base, _ = prep(s, 0.0, ())
            v.append(sum(o.values())); b.append(sum(base.values())); used.append("+".join(sorted(u)))
        d = [x - y for x, y in zip(v, b)]
        print(f"add {'+'.join(models)} W={W}: {v} vs 53c {b} ({sum(d)/len(d):+.2f}, w/l {sum(x>0 for x in d)} {sum(x<0 for x in d)}) used {used}", flush=True)
