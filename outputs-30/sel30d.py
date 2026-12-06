"""E69 + E70 scoring on the corrected T=1.0 pools (paired draws, 8 samples per model, 131 tasks):
E69 confidence (outputs-30/conf30_<model>.json, conf30.py):
  CISC   each candidate's vote x exp(z / tau), z = mean token log-prob averaged over both models (comparable
         across models), divided by the task's best z first; tau in {0.05, 0.1, 0.2}
  DeepConf keep only the most confident eta% of each model's candidates (lowest 8-token-window confidence under
         the model that wrote it), then vote; eta in {90, 75, 50}
E70 beam anchors (outputs-21/raw-21_<model>-beam8.jsonl): the greedy answer of each model is replaced by its top
  beam (beam search, 8 beams); optionally all 8 beams also vote (weight 0.5 or 1).
Every rule is also combined with V24's rule (Seed x1.5 + V23 prediction bonus mu=2).
"""
# Generative AI usage: written with help from Claude (Anthropic).
import hashlib, json, math, random, statistics
from collections import Counter, defaultdict
import sel30 as S
import sel30c as C

key = lambda text: hashlib.sha1(text.encode()).hexdigest()[:16]
CONF = {m: json.loads((S.OUT / f"conf30_{m}.json").read_text()) for m in ("seed-coder-8b", "coder-7b")}
BEAM = {m: S.load(f"{m}-beam8") for m in ("seed-coder-8b", "coder-7b")}


def build():
    """Pools as in sel30 but each candidate also carries its text key; plus beam candidates per model."""
    cache = json.loads(S.CACHE_P.read_text())
    Sd, Cd = [S.load(t) for t in S.SEED_T1], [S.load(t) for t in S.C7_T1]
    pools = {}
    todo_any = False
    for t in Sd[0]:
        if t not in S.BY_ID or not all(t in s for s in Sd + Cd) or t not in BEAM["seed-coder-8b"] or t not in BEAM["coder-7b"]:
            continue
        r = S.BY_ID[t]; inputs = S.g["assert_inputs"](r) or []
        items = [("s", "g", Sd[0][t]["greedy"][0]), ("c", "g", Cd[0][t]["greedy"][0])]
        items += [("s", "b", a) for a in BEAM["seed-coder-8b"][t]["beams"]] + [("c", "b", a) for a in BEAM["coder-7b"][t]["beams"]]
        items += [("s", "x", a) for s in Sd for a in s[t]["samples"]] + [("c", "x", a) for s in Cd for a in s[t]["samples"]]
        codes = [S.g["clean_code"](a, r) for _, _, a in items]
        todo = [c for c in dict.fromkeys(codes) if f"{t}\n{c}" not in cache]
        if todo:
            todo_any = True
            if inputs:
                _, outs = S.g["run_candidates"](dict(r, inputs=inputs), todo)
                outs = [json.dumps(S.g["canonical"](o), sort_keys=True) if o else None for o in outs]
            else:
                outs = [None] * len(todo)
            for c, o in zip(todo, outs):
                cache[f"{t}\n{c}"] = [o, S.g["passes_dev"](r, c)]
        cands = []
        for (m, kind, text), c in zip(items, codes):
            o, ok = cache[f"{t}\n{c}"]
            per = tuple(json.dumps(v, sort_keys=True) for v in json.loads(o)) if o else None
            st = [CONF[mm].get(t, {}).get(key(text)) for mm in ("seed-coder-8b", "coder-7b")]
            cands.append(dict(m=m, kind=kind, out=o, per=per, ok=ok, conf=st))
        pools[t] = dict(inputs=bool(inputs), cands=cands)
    if todo_any:
        S.CACHE_P.write_text(json.dumps(cache))
    return pools


def draw(pool, rng, beam_anchor=False, beams=0.0):
    c = pool["cands"]
    g = [x for x in c if x["kind"] == "g"]
    if beam_anchor:  # the top beam of each model replaces its greedy answer
        g = [next(x for x in c if x["kind"] == "b" and x["m"] == m) for m in ("s", "c")]
    out = list(g)
    if beams:
        out += [dict(x, w=beams) for x in c if x["kind"] == "b"]
    out += rng.sample([x for x in c if x["kind"] == "x" and x["m"] == "s"], 8)
    out += rng.sample([x for x in c if x["kind"] == "x" and x["m"] == "c"], 8)
    return out


def z(x):
    st = x["conf"]
    return None if any(s is None for s in st) else sum(s["lp"] for s in st) / 2


def pick(t, cands, w_seed=1.0, mu=0.0, tau=None, eta=None):
    live = [(i, x) for i, x in enumerate(cands) if x["out"] is not None]
    if eta:  # DeepConf: keep the most confident eta% per model (confidence under the model that wrote it)
        keep = []
        for m, mi in (("s", 0), ("c", 1)):
            mine = [(i, x) for i, x in live if x["m"] == m]
            sc = sorted(mine, key=lambda ix: -(ix[1]["conf"][mi]["conf_min8"] if ix[1]["conf"][mi] else -1e9))
            keep += sc[:max(1, math.ceil(len(sc) * eta / 100))]
        live = sorted(keep, key=lambda ix: ix[0]) or live
    if not live:
        return None
    zs = [z(x) for _, x in live]
    zmax = max((v for v in zs if v is not None), default=0.0)
    score, first, per = defaultdict(float), {}, {}
    for (i, x), zi in zip(live, zs):
        w = (w_seed if x["m"] == "s" else 1.0) * x.get("w", 1.0)
        if tau and zi is not None:
            w *= math.exp((zi - zmax) / tau)
        score[x["out"]] += w; first.setdefault(x["out"], i); per[x["out"]] = x["per"]
    if mu and len(score) > 1:
        for o in score:
            score[o] += mu * sum(C.share(k, t, per[o]) for k in ("seed", "c7"))
    return max(score, key=lambda o: (score[o], -first[o]))


def correct(pool):
    return {x["out"] for x in pool["cands"] if x["ok"] and x["out"] is not None}


def run(pools, draws, rule, pt):
    tot = 0
    for t, pool in pools.items():
        cands = draws[t]
        if not pool["inputs"]:
            ok = cands[0]["ok"]
        else:
            o = pick(t, cands, **rule)
            ok = cands[0]["ok"] if o is None else o in correct(pool)
        tot += ok; pt[t] += ok
    return tot


if __name__ == "__main__":
    pools = build()
    V24 = dict(w_seed=1.5, mu=2)
    setups = {"greedy anchors": dict(), "beam anchors": dict(beam_anchor=True),
              "beam anchors + 8 beams x0.5": dict(beam_anchor=True, beams=0.5),
              "beam anchors + 8 beams x1": dict(beam_anchor=True, beams=1.0)}
    rules = {"plain": {}, "V24 rule": V24}
    for tau in (0.05, 0.1, 0.2):
        rules[f"CISC tau={tau}"] = dict(tau=tau); rules[f"V24 + CISC tau={tau}"] = dict(V24, tau=tau)
    for eta in (90, 75, 50):
        rules[f"DeepConf top {eta}%"] = dict(eta=eta); rules[f"V24 + DeepConf top {eta}%"] = dict(V24, eta=eta)
    L = [f"E69/E70 confidence and beam anchors, {len(pools)} tasks, 300 paired draws (same random samples in every row)"]
    res, pt = {}, {}
    for sname, skw in setups.items():
        rng = random.Random(2026)
        draws = [{t: draw(p, rng, **skw) for t, p in pools.items()} for _ in range(300)]
        rule_names = rules if sname == "greedy anchors" else {k: v for k, v in rules.items() if k in ("plain", "V24 rule")}
        for rname, rule in rule_names.items():
            lab = f"{sname} | {rname}"; pt[lab] = Counter()
            res[lab] = [run(pools, d, rule, pt[lab]) for d in draws]
    base = res["greedy anchors | plain"]; v24 = res["greedy anchors | V24 rule"]
    L.append(f"{'setup | rule':58s} {'mean':>7s} {'vs V21':>7s} {'vs V24':>7s} {'task-se':>7s} {'+/- vs V24':>11s}")
    for lab, xs in res.items():
        a = [u - v for u, v in zip(xs, base)]; b = [u - v for u, v in zip(xs, v24)]
        gain = [(pt[lab][t] - pt["greedy anchors | V24 rule"][t]) / 300 for t in pools]
        L.append(f"{lab:58s} {statistics.mean(xs):7.2f} {statistics.mean(a):+7.2f} {statistics.mean(b):+7.2f} "
                 f"{statistics.pstdev(gain) * len(gain) ** .5:7.2f} {sum(x > 0 for x in b):5d}/{sum(x < 0 for x in b):<5d}")
    print("\n".join(L))
    (S.OUT / "sel30d.log").write_text("\n".join(L) + "\n")
