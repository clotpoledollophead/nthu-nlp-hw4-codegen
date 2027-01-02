"""Why the search programs in ANSWERS.jsonl fail: runs each one on every input and prints the result or the error. Written with Claude."""
import json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
p = Path(__file__).resolve().parents[1] / "v47/search80.py"; g = {"__name__": "x", "__file__": str(p)}
exec(compile(p.read_text().split('if __name__ == "__main__" and sys.argv[1] == "prep"')[0], "s", "exec"), g)
rows, only = g["rows"], set(sys.argv[2:])
def one(a):
    t, i, s = a; r, _, sig = rows[t]; c = g["program"](s, sig.group(1), sig.group(2)); out = []
    if not c: return t, i, ["incomplete, missing " + ",".join(f for f in g["FOUR"] if f"def {f}(" not in s) + f" ({len(s)} characters)"]
    for inp in r["inputs"]:
        try:
            q = subprocess.run([sys.executable, "-I", "-c", c + f"\n\nprint(repr({sig.group(1)}(*{inp})))"], capture_output=True, text=True, timeout=12)
            out.append(q.stdout.strip()[-40:] if q.returncode == 0 else "ERR " + (q.stderr.strip().splitlines() or ["?"])[-1][:90])
        except subprocess.TimeoutExpired: out.append("TIMEOUT")
    return t, i, out
jobs = [(x.get("id", x.get("task_id")), i, s) for x in map(json.loads, open(sys.argv[1])) for i, s in enumerate(x.get("texts", x.get("samples"))) if not only or x.get("id", x.get("task_id"))[5:] in only]
with ThreadPoolExecutor(6) as ex:
    for t, i, o in ex.map(one, jobs): print(t[5:], i, " | ".join(o))
