"""Measured numbers of version 95 for the report -> numbers95.json: those of ../v94nb/numbers94.py (same counts, for version 95's signals, CSV and verdicts), then the row of version 94 and the new last row in the table of steps, and the number of answers that differ from version 94.
measured95.json: "PARTS" (as in make95.py), "NEW95" (what is new, for the table of versions), "STEP95" (short, for the table of steps), "PAIRS_TEXT", "KNOWN94", "BLIND", "score94", after an upload "score95". read95/verdicts95.json: the blind verdicts of version 94 and the new ones
({task: better|worse|both|open}, compared with version 87). Usage: numbers95.py (TAG=_v95; env TAG, CSV, MEASURED, OUT: other places, for a trial run). Generative AI usage: written with Claude."""
import json, os, subprocess, sys; from pathlib import Path
HERE = Path(__file__).resolve().parent; O47 = HERE.parent; TAG = os.environ.get("TAG", "_v95"); CSV95 = os.environ.get("CSV", str(O47 / "submission-v95.csv")); OUT95 = Path(os.environ.get("OUT", HERE / "numbers95.json")); MEASURED = os.environ.get("MEASURED", str(HERE / "measured95.json")); M = json.load(open(MEASURED))
r = subprocess.run([sys.executable, "-W", "ignore", str(O47 / "v94nb/numbers94.py")], env={**os.environ, "TAG": TAG, "CSV": CSV95, "MEASURED": MEASURED, "OUT": str(OUT95), "VERDICTS": str(HERE / "read95/verdicts95.json")}, capture_output=True, text=True)
print("\n".join(l[:900] for l in r.stdout.split("\n") if l.startswith(("changed", "different", "labelled")))); assert r.returncode == 0, r.stderr[-1500:]
N = json.load(open(OUT95)); old = json.load(open(O47 / "v94nb/numbers94.json")); cells = lambda row: [x.strip().strip("*") for x in row.strip("|").split(" | ")]
rows, last = old["ABLATION"].split("\n"), cells(N["ABLATION"].split("\n")[-1]); before = cells(rows[-1]); assert before[0].endswith("（最終系統）"), before
N["ABLATION"] = "\n".join(rows[:-1] + ["| " + " | ".join([before[0].replace("（最終系統）", "（版本 94）")] + before[1:]) + " |", "| " + " | ".join([f"**＋{M['STEP95']}（最終系統）**"] + [f"**{x}**" for x in last[1:]]) + " |"])
sys.path.insert(0, str(O47 / "v89nb")); sys.argv = ["x"]
from score89 import V, read
a, b = read(str(O47 / "submission-v94.csv")), read(CSV95); diff = sorted((t for t in a if V.K(a[t]) != V.K(b[t])), key=lambda t: int(t[5:]))
N.update(SCORE94=M["score94"], SCORE95=M.get("score95", "（尚未上傳）"), NEW95=M["NEW95"], DIFF95=len(diff)); json.dump(N, open(OUT95, "w"), ensure_ascii=False, indent=1)
print("different from version 94:", " ".join(t[5:] for t in diff) or "none"); print(N["ABLATION"]); print({k: N[k] for k in ("SCORE95", "UNSURE", "UNSURET", "DIFF94", "DIFF95", "EXCH", "EXBETTER", "EXWORSE", "EXOPENTEXT", "OWNCH", "V89O", "V89S")})
