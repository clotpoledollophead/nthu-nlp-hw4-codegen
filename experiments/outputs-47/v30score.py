"""V30: rank every (rank, lr, batch, epoch) of the 1.5B LoRA search by vote on dev 31 + holdout 20 (51 tasks).
Also prints the mean over training seeds when a configuration was run with several (--train-seed)."""
import json, re
from collections import defaultdict
from pathlib import Path

import sys; V = Path(__file__).parent / (sys.argv[1] if len(sys.argv) > 1 else "v30")  # V32: python v30score.py v32
rows = []
for h in sorted(V.glob("*/history-24.json")):
    d = json.loads(h.read_text()); a = d["args"]; name = h.parent.name
    cfg = name.rsplit("-t", 1)[0]
    for ep, ev in d["evals"].items():
        e = int(ep.replace("epoch", ""))
        vote = ev["dev"]["vote"] + ev["holdout"]["vote"]
        rows.append((cfg, e, name, vote, ev["dev"]["vote"], ev["holdout"]["vote"],
                     ev["dev"]["greedy"] + ev["holdout"]["greedy"], d["epochs"].get(str(e), d["epochs"].get(e))))
by = defaultdict(list)
for cfg, e, name, vote, dv, hv, gr, loss in rows:
    by[(cfg, e)].append((vote, dv, hv, gr))
print("reference: V29 step 1 (r8 lr5e-5 b2, 5 epochs) and the untrained model (epoch 0) are in repro-step1.log")
print(f"{'config':24} {'ep':>2} {'seeds':>5} {'vote/51':>8} {'dev/31':>7} {'hold/20':>8} {'greedy/51':>9}")
ranked = sorted(by.items(), key=lambda kv: -sum(v[0] for v in kv[1]) / len(kv[1]))
for (cfg, e), vs in ranked[:40]:
    n = len(vs); m = lambda i: sum(v[i] for v in vs) / n
    print(f"{cfg:24} {e:>2} {n:>5} {m(0):>8.2f} {m(1):>7.2f} {m(2):>8.2f} {m(3):>9.2f}")
print(f"\n{len(by)} (config, epoch) points from {len({r[2] for r in rows})} runs")

# every run and epoch, unaggregated
with open(V / "all_results.tsv", "w") as f:
    f.write("run\tconfig\tepoch\tvote51\tdev31\thold20\tgreedy51\ttrain_loss\n")
    for cfg, e, name, vote, dv, hv, gr, loss in sorted(rows, key=lambda r: (r[2], r[1])):
        f.write(f"{name}\t{cfg}\t{e}\t{vote}\t{dv}\t{hv}\t{gr}\t{loss}\n")
# markdown matrix for EXPERIMENTS.md: one row per configuration, vote/51 at each epoch (mean over seeds)
eps = sorted({e for _, e in by})
parse = lambda c: re.fullmatch(r"r(\d+)-lr([0-9.e-]+)-b(\d+)", c).groups()  # (rank, lr, batch)
cfgs = sorted({c for c, _ in by}, key=lambda c: (int(parse(c)[2]), int(parse(c)[0]), float(parse(c)[1])))
with open(V / "all_results.md", "w") as f:
    f.write("| batch | rank | lr | " + " | ".join(f"ep{e}" for e in eps) + " | best |\n")
    f.write("|---|---|---|" + "---|" * (len(eps) + 1) + "\n")
    for c in cfgs:
        r, lr, b = parse(c)
        vals = [sum(v[0] for v in by[(c, e)]) / len(by[(c, e)]) if (c, e) in by else None for e in eps]
        best = max(v for v in vals if v is not None)
        cell = lambda v: "—" if v is None else (f"**{v:g}**" if v == best else f"{v:g}")
        f.write(f"| {b} | {r} | {lr} | " + " | ".join(cell(v) for v in vals) + f" | {best:g} |\n")
print(f"wrote {V / 'all_results.tsv'} ({len(rows)} rows) and {V / 'all_results.md'} ({len(cfgs)} configs)")
