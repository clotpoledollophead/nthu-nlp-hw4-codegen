"""E460: do the advocates of E453 give up more often for our answer or for the other result? N = share of "No reading leads to this result." for the present answer minus the share for the other result, mean of both speakers. Known tasks only; writes n460.json {"MODE|TASK|NEW RESULT": [N of Qwen3-8B, N of Qwen3.5-9B]} for all comparisons. Usage: eval460.py. Generative AI usage: written with help from Claude."""
import io, contextlib, os, sys, json, re
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(H); sys.path.insert(0, f"{O}/night"); sys.argv = ["x"]
with contextlib.redirect_stdout(io.StringIO()): import eval445 as E
lo, SAME = E.lo, E.SAME
HEAD = {f"{m}|{k}": d for m in ("orig", "short2", "test") for f in (f"{O}/e452/heads_{m}.json", f"{O}/e452/heads2_{m}.json") if os.path.exists(f) for k, d in json.load(open(f)).items()}
gave_up = lambda t: bool(re.match(r'\W*no (reasonable )?reading\b.{0,40}\bleads?\b', t.strip(), re.I))
def speaker(name):
    out, n, up = {}, 0, 0
    for r in map(json.loads, open(f"{O}/e453/out_speak_{name}.jsonl")):
        m, t, k, order, side = r["id"].split("|"); d = HEAD[f"{m}|{t}|{k}"]; new = (side == "B") == (order == "old first")
        for text in r["texts"]: g = gave_up(text); n += 1; up += g; out.setdefault((m, t, d["new"]), {True: [], False: []})[new].append(g)
    print(name, "answers", n, "gave up", f"{up} ({up / n:.0%})"); return {k: sum(v[False]) / len(v[False]) - sum(v[True]) / len(v[True]) for k, v in out.items() if v[True] and v[False]}
N3, N35 = speaker("q3"), speaker("q35"); N = {k: (N3[k] + N35[k]) / 2 for k in N3 if k in N35}; json.dump({"|".join(k): [N3[k], N35[k]] for k in N}, open(f"{H}/n460.json", "w"))
auc = lambda a, b: sum((x > y) + (x == y) / 2 for x in a for y in b) / (len(a) * len(b)) if a and b else float("nan")
def line(name, ev):
    r = []
    for m in ("orig", "short2"):
        X = [(E.outcome(m, k.split("|")[0], c), ev(E.F_new[m][k], (m, k.split("|")[0], c["new"]))) for k, c in E.NEW_[m].items() if (m, k.split("|")[0]) in E.TASKS]; X = [(o == "right", v) for o, v in X if o != "neither" and v is not None]; r.append((auc([v for o, v in X if o], [v for o, v in X if not o]), sum(o for o, _ in X), sum(not o for o, _ in X)))
    print(f"{name:26}", " | ".join(f"{m} {v:.3f} ({a}/{b})" for m, (v, a, b) in zip(("labelled", "practice"), r))); return [v for v, *_ in r]
pj = lambda f, i: lo(f["P"] or 0) + SAME * lo(f["J"] or 0)
line("J", lambda f, i: f["J"]); line("N Qwen3-8B", lambda f, i: N3.get(i)); line("N Qwen3.5-9B", lambda f, i: N35.get(i)); line("N", lambda f, i: N.get(i)); a = line("P + J", pj); b = line("P + J + N", lambda f, i: pj(f, i) + SAME * lo(N.get(i, 0))); g = [y - x for x, y in zip(a, b)]
print(f"gain labelled {g[0]:+.3f}, practice {g[1]:+.3f}, mean {sum(g) / 2:+.3f} ->", "PASSED" if sum(g) / 2 >= 0.02 and min(g) >= -0.01 else "failed")
