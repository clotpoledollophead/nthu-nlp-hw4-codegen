"""Idea E: which saved extra sample sets exist for the test tasks, and how many samples each has (to use as weak extra voters). Written with Claude."""
import glob, json, os
for f in sorted(glob.glob("../*/*.jsonl")):
    if os.path.islink(f) or os.path.getsize(f) < 2000 or "q7" in f or "_in" in f: continue
    try: r = [json.loads(l) for l in open(f)]
    except Exception: continue
    if not r or not isinstance(r[0], dict): continue
    fld = next((k for k in ("samples", "texts") if k in r[0]), None); i = next((k for k in ("task_id", "id") if k in r[0]), None)
    if fld and i: print(f"{f[3:]:40s} rows {len(r):5d} samples {len(r[0][fld])} id {r[0][i]}")
