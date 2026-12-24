"""List for the blind reading (show338.py): all test answers in which a CSV differs from another one, by default version 92's. Usage: csv338.py NEW.csv OUT.json [skip=TASK,TASK]; skip = tasks whose two answers were read before. Written with Claude."""
import csv, json, sys; from pathlib import Path
O = Path(__file__).resolve().parents[1]; csv.field_size_limit(10**9); A = sys.argv[1:]; rd = lambda p: {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(p, encoding="utf-8-sig"))}
num = lambda v: float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else [num(x) for x in v] if isinstance(v, list) else {k: num(x) for k, x in v.items()} if isinstance(v, dict) else v
K = lambda o: json.dumps(num(o), sort_keys=True); skip = next((a[5:].split(",") for a in A if a.startswith("skip=")), []); new, old = rd(A[0]), rd(O / "submission-v92.csv"); ch = sorted((t for t in old if K(new[t]) != K(old[t])), key=lambda t: int(t[5:]))
json.dump({t: [(new[t], ["new"])] for t in ch if t[5:] not in skip}, open(A[1], "w")); print(len(ch), "answers differ from version 92; to read:", len([t for t in ch if t[5:] not in skip]))
