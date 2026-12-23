"""read() and same() of compare_base87.py for other scripts. Written with Claude."""
import csv, json
csv.field_size_limit(10**9)
def read(p): return {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(p))}
def same(a, b):
    if isinstance(a, bool) or isinstance(b, bool): return a is b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)): return a == b or abs(a - b) <= 1e-9
    if isinstance(a, list) and isinstance(b, list): return len(a) == len(b) and all(map(same, a, b))
    if isinstance(a, dict) and isinstance(b, dict): return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    return type(a) == type(b) and a == b
