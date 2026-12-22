"""Evidence for V69's input_unchanged and individually_per_item: which train/dev reference answers and which test answers
(V61, V69 rehearsal) break them. Written with help from Claude (Anthropic)."""
import csv, json, re, sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]
import common47 as C, rules58 as R
g = C.g; d = lambda r: r["prompt"].split("\n\nImplement")[0]
rs = C.TRAIN + C.DEV
ref = dict(zip([r["task_id"] for r in rs], g["sandbox_pool"].map(lambda r: g["collect_outputs"](r, r["code"]), rs)))
one = [r for r in rs if ref[r["task_id"]] and len(ref[r["task_id"]]) >= 3 and all(a is not None and len(a) == 1 for a in R._args(r["inputs"]))]
raw = lambda r, o: all(R._plain_json(a[0]) is not None and R._plain_json(a[0]) == R._plain_json(v) for a, v in zip(R._args(r["inputs"]), o))
print(f"references with outputs {sum(bool(v) for v in ref.values())}, one argument and >= 3 calls {len(one)}; input handed back unchanged:",
      [(r["task_id"], d(r)[:60]) for r in one if raw(r, ref[r["task_id"]])])
new = ("input_unchanged", "individually_per_item")
hit = lambda r, o: [n for n in R.violations(d(r), r["inputs"], o, ("g",)) if n in new]
print("references that break the new rules:", [(r["task_id"], hit(r, ref[r["task_id"]])) for r in rs if ref[r["task_id"]] and hit(r, ref[r["task_id"]])])
print("'individual' in references:", [(r["task_id"], d(r)[:90]) for r in rs if re.search(r"\bindividual", d(r), re.I)])
print("'individual' in test:", [(r["task_id"], d(r)[:90]) for r in C.TEST if re.search(r"\bindividual", d(r), re.I)])
for name, f in [("V61", "../submission-v61.csv")] + [(a, a) for a in sys.argv[1:]]:
    V = {x["task_id"]: json.loads(x["outputs"]) for x in csv.DictReader(open(f))}
    print(name[-20:], "answers that break them:", [(r["task_id"], hit(r, V[r["task_id"]])) for r in C.TEST if hit(r, V[r["task_id"]])],
          "| unchanged input allowed by the wording:", [r["task_id"] for r in C.TEST if len(V[r["task_id"]]) >= 3 and all(a is not None and len(a) == 1 for a in R._args(r["inputs"])) and raw(r, V[r["task_id"]]) and not hit(r, V[r["task_id"]])])
