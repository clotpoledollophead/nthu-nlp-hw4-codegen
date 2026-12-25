"""List for the blind reading (../e338/show338.py): all test answers in which a CSV differs from version 100's, with version 100's answer as the old one. Usage: diff97.py NEW.csv OUT.json [BASE.csv]. Written with Claude."""
import csv, json, sys; from pathlib import Path
O = Path(__file__).resolve().parents[1]; csv.field_size_limit(10**9); rd = lambda p: {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(p, encoding="utf-8-sig"))}
num = lambda v: float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else [num(x) for x in v] if isinstance(v, list) else {k: num(x) for k, x in v.items()} if isinstance(v, dict) else v
K = lambda o: json.dumps(num(o), sort_keys=True); base = sys.argv[3] if len(sys.argv) > 3 else O / "submission-v100.csv"; new, old = rd(sys.argv[1]), rd(base); ch = sorted((t for t in old if K(new[t]) != K(old[t])), key=lambda t: int(t[5:]))
json.dump({t: [(new[t], ["new"])] for t in ch}, open(sys.argv[2], "w")); print(len(ch), "answers differ from version 100:", " ".join(t[5:] for t in ch))
