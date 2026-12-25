"""E375: the second final file, third version. As ../e355/hedge2.py (the better of two files counts on the private part; weights of the evidence uncertain), but the probabilities of the precise descriptions are averaged over several sets of evidence (the judge texts of versions 92 and 94, each with its second look
at the closest decisions), because the two texts rate the same close decisions quite differently. Every set of evidence is one group of draws, so a second file is only worth much if it pays under both. No task numbers, no leaderboard scores, no reference results of the test.
Usage: hedge3.py FIRST.csv [OUT.csv] exact=_a,_nmwtual [short=_s4] [second=OTHER.csv ...]   (env DRAWS per set of evidence, MOST). hedge3.py --dump TAG own|exact FIRST.csv OUT.pkl: one set of evidence (called by itself). Written with Claude."""
import csv, json, os, pickle, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); O47 = os.path.dirname(HERE); csv.field_size_limit(10 ** 9)
if sys.argv[1] == "--dump":
    tag, part, first, out = sys.argv[2:6]; out = os.path.abspath(out); sys.argv = ["x", tag, os.path.abspath(first)]; sys.path.insert(0, f"{O47}/e355")
    from hedge2 import *
    T = draws(part == "own"); pickle.dump({t: ([V.K(r) for r in res], [json.dumps(r) for r in res], P.astype(np.float32)) for t, (res, P) in T.items()}, open(out, "wb")); raise SystemExit
A = sys.argv[1:]; ARG = [a.split("=", 1) for a in A if "=" in a]; FILES = [a for a in A if "=" not in a]; FIRST = os.path.abspath(FILES[0]); OUT = os.path.abspath(FILES[1]) if len(FILES) > 1 else None; get = lambda k, d="": next((v for x, v in ARG if x == k), d); EXACT = get("exact").split(","); SHORT = get("short", "_s4"); OTHERS = [os.path.abspath(v) for k, v in ARG if k == "second"]
TMP = os.environ.get("TMPDIR", "/tmp"); jobs = [(tag, part, f"{TMP}/hedge3_{tag}_{part}_{os.getpid()}.pkl") for tag, part in [(SHORT, "own")] + [(t, "exact") for t in EXACT]]; run = []
for tag, part, out in jobs: run.append((tag, part, subprocess.Popen([sys.executable, "-W", "ignore", os.path.abspath(__file__), "--dump", tag, part, FIRST, out], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env={**os.environ, **({"SHORT2": "_s3", "KINDS_S": "J P T EP"} if part == "own" else {})})))
for tag, part, p in run:
    o, e = p.communicate(); assert p.returncode == 0, (tag, part, e[-1500:]); print(f"{tag:10}", next(l for l in o.split("\n") if "disputed tasks" in l))
D = [pickle.load(open(out, "rb")) for *_, out in jobs]; [os.remove(out) for *_, out in jobs]; M = next(iter(D[0].values()))[2].shape[0]; S = len(EXACT); T = {}
for t, (k, r, P) in D[0].items(): T[t] = (k, r, np.concatenate([P] * S))
for t in set().union(*(set(d) for d in D[1:])):
    keys, text = [], {}
    for d in D[1:]:
        if t in d: [keys.append(k) or text.setdefault(k, r) for k, r in zip(d[t][0], d[t][1]) if k not in keys]
    parts = []
    for d in D[1:]:
        q = np.zeros((M, len(keys)), np.float32)
        if t in d:
            for i, k in enumerate(d[t][0]): q[:, keys.index(k)] = d[t][2][:, i]
        else: q[:, 0] = 1.0  # not disputed there
        parts.append(q)
    T[t] = (keys, [text[k] for k in keys], np.concatenate(parts))
sys.path.insert(0, f"{O47}/v89nb"); sys.argv = ["x"]
from score89 import V
rows = list(csv.DictReader(open(FIRST))); NOW = {r["task_id"]: V.K(json.loads(r["outputs"])) for r in rows}; idx = {t: T[t][0].index(NOW[t]) if NOW[t] in T[t][0] else None for t in T}; lost = [t for t in T if idx[t] is None]; print(len(T), "disputed tasks;", "the first file's answer is not a candidate:", lost); T = {t: v for t, v in T.items() if idx[t] is not None}
PART, N = 2 / 3, 60; VAL = np.arange(-N, N + 1); start = lambda: np.eye(2 * N + 1)[N][None].repeat(M * S, 0); by = lambda x: " / ".join(f"{x[i * M:(i + 1) * M].mean():+.2f}" for i in range(S))
def add_task(d, a, b): n = d * (1 - PART * (a + b))[:, None]; n[:, 1:] += d[:, :-1] * (PART * b)[:, None]; n[:, :-1] += d[:, 1:] * (PART * a)[:, None]; return n
gain = lambda d: d @ np.maximum(VAL, 0); net = lambda d: d @ VAL
for p in OTHERS:
    other = {r["task_id"]: V.K(json.loads(r["outputs"])) for r in csv.DictReader(open(p))}; ch = [t for t in T if other[t] != NOW[t]]; d = start(); unknown = [t for t in ch if other[t] not in T[t][0]] + [t for t in NOW if t not in T and other[t] != NOW[t]]
    for t in ch:
        if other[t] in T[t][0]: d = add_task(d, T[t][2][:, idx[t]], T[t][2][:, T[t][0].index(other[t])])
    print(f"second file {os.path.basename(p)}: {len(ch)} other answers (without a probability: {unknown}); expected gain {gain(d).mean():.2f} private tasks ({by(gain(d))}), alone {net(d).mean():+.2f} ({by(net(d))})")
chosen, best, d = [], 0.0, start()
while len(chosen) < int(os.environ.get("MOST", 40)):
    top = max(((gain(add_task(d, P[:, idx[t]], P[:, i])).mean(), t, i) for t, (k, _, P) in T.items() if t not in {x for x, _ in chosen} for i in sorted((j for j in range(len(k)) if j != idx[t]), key=lambda j: -P[:, j].mean())[:1]), key=lambda x: x[0])
    if top[0] <= best + 1e-3: break
    best, t, i = top; P = T[t][2]; chosen.append((t, i)); d = add_task(d, P[:, idx[t]], P[:, i]); print(f"{len(chosen):2} {t:10} answer {P[:, idx[t]].mean():.2f} ({by(P[:, idx[t]])}) other {P[:, i].mean():.2f} ({by(P[:, i])}) -> expected gain {best:.3f}")
print(f"{len(chosen)} answers differ; expected gain {best:.2f} private tasks ({by(gain(d))}), {best / 400:.4f}; the second file alone {net(d).mean():+.2f} ({by(net(d))})")
if OUT:
    new = {t: T[t][1][i] for t, i in chosen}
    with open(OUT, "w", newline="") as f: z = csv.DictWriter(f, fieldnames=rows[0].keys()); z.writeheader(); z.writerows({**r, "outputs": new[r["task_id"]]} if r["task_id"] in new else r for r in rows)
    print("wrote", OUT)
