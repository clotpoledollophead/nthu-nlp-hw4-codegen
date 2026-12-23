"""E246b: ways to merge the second answers, fixed 12-23 22:03 before any test result, all with 7B x1 and the repaired Qwen3-8B x10 per program as in way A:
  A     = ES programs of both reasoning models x10 (E246);   A_E = Qwen3-8B's E programs instead of its ES programs;   A_all = ES of both + E of Qwen3-8B, x10 each.
Passes: blind reading (E248) at least +4 with worse <= better / 3; several pass: largest better - worse, then fewer changes. Writes changes_b.json. Usage: eval246b.py. Written with Claude."""
import csv, os, sys; sys.argv = sys.argv[:1]; H6 = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(H6, "../e221")); sys.path[:0] = [os.getcwd(), "../e216"]
from eval221 import *
csv.field_size_limit(10**9); old = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(O / "submission-v87.csv"))}; store6 = os.path.join(H6, "outs246.json"); D6 = json.load(open(store6)) if os.path.exists(store6) else {}; cuts = Counter(); jobs = []
for m, f in (("q3", "../v87nb/second3_out.{}.jsonl"), ("q35", "../v87nb/second35_out.{}.jsonl"), ("e3", "../e246/secondE3_out.{}.jsonl"), ("e35", "../e246/secondE35_out.{}.jsonl")):
    for i in (0, 1):
        if not os.path.exists(f.format(i)): continue
        for r in map(json.loads, open(f.format(i))):
            cuts[m] += sum(r["cut"]); k = f"{m}|{r['id']}"
            if r["id"] in old and k not in D6: jobs.append((k, r["id"], r["texts"]))
for (k, *_), o in zip(jobs, g["sandbox_pool"].map(lambda j: [g["collect_outputs"](ROW[j[1]], g["clean_code"](x, ROW[j[1]])) for x in j[2]], jobs)): D6[k] = o
json.dump(D6, open(store6, "w")); new = {}
for k, o in D6.items(): m, t = k.split("|"); new.setdefault(t, {})[m] = o
SP = json.load(open(O / "e247/split247lm.json")); rew = {t for t in SP["test"] if SP["test"][t] < SP["cut"]}; WAYS = {"A": ("q3", "q35"), "A_E": ("e3", "q35"), "A_all": ("q3", "e3", "q35")}; out = {}
print("reasoning cut", dict(cuts), "| tasks per source", {m: sum(m in v for v in new.values()) for m in ("q3", "q35", "e3", "e35")})
for name, src in WAYS.items():
    c = {}
    for t, n in new.items():
        if t not in rew or any(s not in n for s in src): continue
        m = V.TEST[t]; k = lead([(o, 1) for o in m["c7"]] + [(o, 10) for o in m["q3"]] + [(o, 10) for s in src for o in n[s]])
        if k is not None and k != V.K(old[t]): c[t] = next(o for o in m["c7"] + m["q3"] + [o for s in src for o in n[s]] if o and V.K(o) == k)
    out[name] = c
json.dump(out, open(os.path.join(H6, "changes_b.json"), "w")); print({n: len(c) for n, c in out.items()})
