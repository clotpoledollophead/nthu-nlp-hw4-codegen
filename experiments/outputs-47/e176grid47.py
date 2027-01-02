"""E176: grid over the 53c vote parameters (offline, CPU), and the scorer for the E177 temperature grid.
For every seed and offline task, each candidate's output, cluster, rule class and base-prediction bonus are computed
once, and each cluster's first program is checked against the real asserts; the grid is then pure arithmetic:
  cluster score = sum over its candidates of  w_rule * w_src * w_greedy,   + lam * bonus(first candidate)
  w_rule: degenerate -> wd, partial None -> wp, else 1;  w_src: Seed-Coder -> wsc, 7B -> 1;  greedy -> wg.
53c = lam 2, wd 0.1, wp 0.5, wsc 1, wg 1.
Pools: env SC_FILE / C7_FILE (default the 53c pools raw-21_v21t-{sc,c7}-s{s}.jsonl). GRID=0 scores only 53c params.
Usage: [SC_FILE=.. C7_FILE=..] e176grid47.py SEED ..."""
# Generative AI usage: written with help from Claude (Anthropic).
import sys, os, itertools
SEEDS = [int(a) for a in sys.argv[1:]]; sys.argv = sys.argv[:1]
__file__ = "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47/e138rules47.py"
exec(open(__file__).read().split("KINDS=")[0])
k1 = lambda v: J.dumps(g["canonical"](v), sort_keys=True, default=repr)
def nb(v):
    if isinstance(v, bool): return int(v)
    if isinstance(v, (list, tuple)): return [nb(x) for x in v]
    if isinstance(v, dict): return {k: nb(x) for k, x in v.items()}
    return v
def kb(v):
    try: return k1(nb(v))
    except Exception: return None
def pk(t):
    try: return kb(ast.literal_eval(t))
    except Exception: return None
PRED = {t: [pk(x) for x in v] for t, v in J.loads((ROOT / "outputs-47" / "pred153_c7b.json").read_text()).items()}
SC_FILE = os.environ.get("SC_FILE", "raw-21_v21t-sc-s{s}.jsonl"); C7_FILE = os.environ.get("C7_FILE", "raw-21_v21t-c7-s{s}.jsonl")

def prepare(s):
    """Per task: list of clusters (first index, [(rule class, src, greedy)], bonus, passes) and codes[0] pass."""
    sc, c7 = load(R21 / SC_FILE.format(s=s)), load(R21 / C7_FILE.format(s=s))
    out = {}
    for tid, row in rows.items():
        texts = sc[tid]["greedy"] + c7[tid]["greedy"] + sc[tid]["samples"] + c7[tid]["samples"]
        meta = [("sc", True), ("c7", True)] + [("sc", False)] * len(sc[tid]["samples"]) + [("c7", False)] * len(c7[tid]["samples"])
        codes, outs = g["run_candidates"](row, texts)
        p = PRED[tid]
        cl = {}
        for i, o in enumerate(outs):
            if not o: continue
            cls = "d" if degen(row, o, "both") else "p" if 0 < sum(v is None for v in o) < len(o) else "n"
            k = k1(o)
            if k not in cl:
                bon = sum(x is not None and kb(v) == x for v, x in zip(o, p))
                cl[k] = [i, [], bon, None]
            cl[k][1].append((cls,) + meta[i])
        for k, c in cl.items():
            c[3] = bool(g["passes_dev"](row, codes[c[0]]))
        out[tid] = (list(cl.values()), bool(g["passes_dev"](row, codes[0])) if not cl else None)
    return out

def score(prep, lam, wd, wp, wsc, wg):
    wr = {"d": wd, "p": wp, "n": 1.0}
    tot = 0
    for clusters, fallback in prep.values():
        if not clusters: tot += fallback; continue
        best = max(clusters, key=lambda c: (sum(wr[r] * (wsc if src == "sc" else 1.0) * (wg if gr else 1.0) for r, src, gr in c[1])
                                            + lam * c[2], -c[0]))
        tot += best[3]
    return tot

BASE = (2, 0.1, 0.5, 1.0, 1.0)
GRID = list(itertools.product([0, 1, 1.5, 2, 3, 4, 6], [0, 0.1, 0.3], [0.25, 0.5, 0.75, 1], [0.75, 1, 1.25, 1.5, 2],
                              [1, 1.5, 2, 3])) if os.environ.get("GRID", "1") != "0" else [BASE]
if BASE not in GRID: GRID.append(BASE)
res = {p: [] for p in GRID}
for s in SEEDS:
    prep = prepare(s)
    for p in GRID: res[p].append(score(prep, *p))
    print(s, "53c params:", res[BASE][-1], flush=True)
b = res[BASE]
def line(p):
    v = res[p]; d = [x - y for x, y in zip(v, b)]
    return (f"lam {p[0]} wd {p[1]} wp {p[2]} wsc {p[3]} wg {p[4]}: {v} avg {sum(v) / len(v):.2f} vs 53c "
            f"{sum(d) / len(d):+.2f} w/l {sum(x > 0 for x in d)} {sum(x < 0 for x in d)}")
print("BASE", line(BASE))
for p in sorted(GRID, key=lambda p: -sum(res[p]))[:25]: print("TOP", line(p))
if len(SEEDS) >= 6 and len(GRID) > 1:  # pick on the first half of the seeds, report the second half
    h = len(SEEDS) // 2
    best = max(GRID, key=lambda p: (sum(res[p][:h]), p == BASE))
    d = [x - y for x, y in zip(res[best][h:], b[h:])]
    print(f"SPLIT best on seeds {SEEDS[:h]}: {best}; on seeds {SEEDS[h:]}: {res[best][h:]} vs 53c {b[h:]} "
          f"({sum(d) / len(d):+.2f}, w/l {sum(x > 0 for x in d)} {sum(x < 0 for x in d)})")
    best2 = max(GRID, key=lambda p: (sum(res[p][h:]), p == BASE))
    d = [x - y for x, y in zip(res[best2][:h], b[:h])]
    print(f"SPLIT best on seeds {SEEDS[h:]}: {best2}; on seeds {SEEDS[:h]}: {res[best2][:h]} vs 53c {b[:h]} "
          f"({sum(d) / len(d):+.2f}, w/l {sum(x > 0 for x in d)} {sum(x < 0 for x in d)})")
