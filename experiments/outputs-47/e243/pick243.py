"""E243c: result of the search (search243.py). For every fold the setting is chosen by the mean log-loss on the other folds and judged on this fold (nested), so the estimate does not profit from the search.
Writes scores_search.json (held-out scores of the nested choice, for eval243.py) and best243.json (setting with the lowest loss on all folds, for the training on all tasks). Usage: pick243.py. Written with Claude."""
import json, sys
from pathlib import Path
H = Path(__file__).resolve().parent; D = {int(p.stem): json.load(open(p)) for p in sorted((H / "search").glob("*.json"))}; F = {i: {int(f): v for f, v in d["folds"].items()} for i, d in D.items()}; full = [i for i in F if len(F[i]) == 5]; m = lambda x: sum(x) / max(len(x), 1)
for i in sorted(F, key=lambda i: m([v["loss"] for v in F[i].values()])): print(f"{i:2d}: folds {len(F[i])} | log-loss {m([v['loss'] for v in F[i].values()]):.3f} | right one preferred {m([v['right'] for v in F[i].values()]):.1%} | {m([v['minutes'] for v in F[i].values()]):.1f} min per fold | {D[i]['setting']}")
if full:
    S, lo, ac, ch = {}, [], [], []
    for f in range(5): b = min(full, key=lambda i: m([v["loss"] for g, v in F[i].items() if g != f])); ch.append(b); lo.append(F[b][f]["loss"]); ac.append(F[b][f]["right"]); S.update(F[b][f]["scores"])
    best = min(full, key=lambda i: m([v["loss"] for v in F[i].values()])); print(f"NESTED: log-loss {m(lo):.3f}, right one preferred {m(ac):.1%}, settings {ch} | first setting (E243) {m([v['loss'] for v in F[0].values()]):.3f}, {m([v['right'] for v in F[0].values()]):.1%}" if 0 in full else f"NESTED {m(lo):.3f} {m(ac):.1%} {ch}"); json.dump({"zero": S, "lora": S}, open(H / "scores_search.json", "w")); json.dump({"id": best, **D[best]["setting"]}, open(H / "best243.json", "w")); print("best on all folds:", best, D[best]["setting"])
