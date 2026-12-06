"""E82: Coder-7B's own "Example: f(x) == y" lines (TDP answers) as self-tests for V28's vote (CodeT-style).
Every candidate of V28's set (Seed original prompt greedy + 8, Coder-7B TDP greedy + 8) runs on every example line
written by the drawn Coder-7B answers. Rules (paired with v28, 300 draws on 131 tasks):
  bonus L     candidate weight 1 + L * (share of the drawn example lines it passes; a line proposed by k drawn
              answers counts k times)
  filter      only candidates passing the most example lines vote (all candidates if none passes any)
  codet       output-group score = group size * number of distinct example lines the group passes (Chen et al. 2023)"""
# Generative AI usage: written with help from Claude (Anthropic).
import ast, json, random, statistics, sys
from collections import Counter, defaultdict
sys.path.insert(0, "/home/S115065538/nthu-nlp-hw4-codegen/outputs-30")
import sel30 as S
g = S.g
OUT = S.ROOT / "outputs-33"; CACHE = OUT / "selftest34.json"

seed = [S.load(t) for t in S.SEED_T1]
tdp = [S.load(f"coder-7b-tdp-s{k}") for k in (0, 1)]
base = S.build_pools(S.SEED_T1, S.C7_T1)
tp = S.build_pools([f"seed-coder-8b-tdp-s0", f"seed-coder-8b-tdp-s1"], ["coder-7b-tdp-s0", "coder-7b-tdp-s1"])
tasks = [t for t in base if t in tp]


def examples(raw, entry):
    out = []
    for line in raw.split("```")[0].splitlines():
        line = line.strip()
        if not line.startswith("Example:"):
            continue
        e = line[len("Example:"):].strip()
        try:
            node = ast.parse(e, mode="eval").body
            if not (isinstance(node, ast.Compare) and len(node.ops) == 1 and isinstance(node.ops[0], ast.Eq)):
                continue
            call = node.left
            if not (isinstance(call, ast.Call) and isinstance(call.func, ast.Name) and call.func.id == entry
                    and not call.keywords):
                continue
            exp = ast.literal_eval(node.comparators[0])
            inp = "(" + "".join(ast.unparse(a) + ", " for a in call.args) + ")"
            ast.literal_eval(inp)
            out.append((inp, json.dumps(g["canonical"](exp), sort_keys=True)))
        except Exception:
            continue
    return out


cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
info = {}
for n, t in enumerate(tasks):
    r = S.BY_ID[t]
    s_items = [("s", True, seed[0][t]["greedy"][0])] + [("s", False, a) for s in seed for a in s[t]["samples"]]
    c_items = [("c", True, tdp[0][t]["greedy"][0])] + [("c", False, a) for s in tdp for a in s[t]["samples"]]
    s_codes = [g["clean_code"](a, r) for _, _, a in s_items]; c_codes = [g["clean_code"](a, r) for _, _, a in c_items]
    c_ex = [examples(a, r["entry_point"]) for _, _, a in c_items]
    allex = sorted({e for ex in c_ex for e in ex})
    todo = [(c, e) for c in dict.fromkeys(s_codes + c_codes) for e in allex if f"{t}\n{c}\n{e[0]}" not in cache]
    if todo:
        def run(ce):
            c, (inp, _) = ce
            o = g["collect_outputs"](dict(r, inputs=[inp]), c)
            return json.dumps(g["canonical"](o[0]), sort_keys=True) if o else None
        for (c, (inp, _)), o in zip(todo, g["sandbox_pool"].map(run, todo)):
            cache[f"{t}\n{c}\n{inp}"] = o
    info[t] = dict(s_codes=s_codes, c_codes=c_codes, c_ex=c_ex)
    if n % 20 == 0:
        CACHE.write_text(json.dumps(cache)); print(n, len(cache), flush=True)
CACHE.write_text(json.dumps(cache))


def passes(t, code, ex):
    return cache.get(f"{t}\n{code}\n{ex[0]}") == ex[1]


# map pool candidates to codes: build_pools order is S greedy, C greedy, S samples, C samples
def with_codes(t):
    bc = [c for c in base[t]["cands"] if c[0] == "s"]  # Seed: greedy then samples, same order as s_codes
    tc = [c for c in tp[t]["cands"] if c[0] == "c"]
    return list(zip(bc, info[t]["s_codes"])), list(zip(tc, info[t]["c_codes"], info[t]["c_ex"]))


RULES = ["v28", "bonus 0.5", "bonus 1", "bonus 2", "filter", "codet"]
rng = random.Random(2026); res = defaultdict(list); per = defaultdict(Counter); nex = []
for _ in range(300):
    tot = Counter()
    for t in tasks:
        sc, cc = with_codes(t)
        d = [sc[0]] + rng.sample(sc[1:], 8)
        e = [cc[0]] + rng.sample(cc[1:], 8)
        cands = [x[0] for x in d[:1]] + [e[0][0]] + [x[0] for x in d[1:]] + [x[0] for x in e[1:]]
        codes = [x[1] for x in d[:1]] + [e[0][1]] + [x[1] for x in d[1:]] + [x[1] for x in e[1:]]
        exw = Counter(ex for x in e for ex in set(x[2]))
        nex.append(len(exw))
        tot_w = sum(exw.values())
        share = [sum(w for ex, w in exw.items() if passes(t, c, ex)) / tot_w if tot_w else 0 for c in codes]
        npass = [sum(passes(t, c, ex) for ex in exw) for c in codes]
        corr = S.correct_outputs(base[t]) | S.correct_outputs(tp[t])
        def ok(o):
            return False if o is None else o in corr
        for r in RULES:
            if not base[t]["inputs"]:
                v = cands[0][4]
            elif r == "v28":
                v = ok(S.pick(cands))
            elif r.startswith("bonus"):
                L = float(r.split()[1]); v = ok(S.pick(cands, w_conf=[1 + L * s for s in share]))
            elif r == "filter":
                m = max(npass); keep = [c for c, k in zip(cands, npass) if k == m] if m else cands
                v = ok(S.pick(keep) or S.pick(cands))
            else:
                grp, first, exs = Counter(), {}, defaultdict(set)
                for i, (c, code) in enumerate(zip(cands, codes)):
                    if c[2] is None:
                        continue
                    grp[c[2]] += 1; first.setdefault(c[2], i)
                    exs[c[2]] |= {ex for ex in exw if passes(t, code, ex)}
                v = ok(max(grp, key=lambda o: (grp[o] * max(len(exs[o]), 1 if not exw else 0), -first[o])) if grp else None)
            tot[r] += v; per[r][t] += v
    for r in RULES:
        res[r].append(tot[r])
L = [f"self-tests from Coder-7B TDP example lines, {len(tasks)} tasks, 300 draws; mean distinct example lines per task {statistics.mean(nex):.1f}"]
for r in RULES:
    d = [x - y for x, y in zip(res[r], res["v28"])]
    se = statistics.pstdev([(per[r][t] - per["v28"][t]) / 300 for t in tasks]) * len(tasks) ** .5
    L.append(f"{r:10s} {statistics.mean(res[r]):7.2f} {statistics.mean(d):+6.2f} se {se:4.2f} {sum(x > 0 for x in d):3d}/{sum(x < 0 for x in d)}")
    moved = sorted(((per[r][t] - per["v28"][t]) / 300, t) for t in tasks if abs(per[r][t] - per["v28"][t]) >= 30)
    if moved:
        L.append("    " + ", ".join(f"{t} {x:+.2f}" for x, t in moved))
print("\n".join(L)); (OUT / "sel34.log").write_text("\n".join(L) + "\n")
