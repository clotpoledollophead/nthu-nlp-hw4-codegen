"""Measured numbers of version 97 for the report -> numbers97.json: those of ../v94nb/numbers94.py (same counts, for version 97's signals, CSV and verdicts), then version 95's row and the new last row in the table of steps, and the number of answers that differ from version 95.
measured97.json: "PARTS" (as in ../v95nb/measured95.json), "NEW97" (what is new, for the table of versions), "STEP97" (short, for the table of steps), "KNOWN94", "BLIND", "score94", "score95", after an upload "score97". read97/verdicts97.json: the verdicts of versions 94 and 95 and the new ones
({task: better|worse|both|open}, compared with version 87). Usage: numbers97.py (env TAG, CSV, MEASURED, OUT: other places, for a trial run). Generative AI usage: written with Claude."""
import json, os, subprocess, sys; from pathlib import Path
HERE = Path(__file__).resolve().parent; O47 = HERE.parent; TAG = os.environ.get("TAG", "_v97"); NEW = os.environ.get("CSV", str(O47 / "submission-v97.csv")); OUT97 = Path(os.environ.get("OUT", HERE / "numbers97.json")); MEASURED = os.environ.get("MEASURED", str(HERE / "measured97.json")); M = json.load(open(MEASURED)); M95 = json.load(open(O47 / "v95nb/measured95.json"))
merged = HERE / "measured_all.json"; merged.write_text(json.dumps({**M95, **M}, ensure_ascii=False, indent=1))
r = subprocess.run([sys.executable, "-W", "ignore", str(O47 / "v94nb/numbers94.py")], env={**os.environ, "TAG": TAG, "CSV": NEW, "MEASURED": str(merged), "OUT": str(OUT97), "VERDICTS": str(HERE / "read97/verdicts97.json")}, capture_output=True, text=True)
print("\n".join(l[:900] for l in r.stdout.split("\n") if l.startswith(("changed", "different", "labelled")))); assert r.returncode == 0, r.stderr[-1500:]
N = json.load(open(OUT97)); old = json.load(open(O47 / "v95nb/numbers95.json")); cells = lambda row: [x.strip().strip("*") for x in row.strip("|").split(" | ")]
rows, last = old["ABLATION"].split("\n"), cells(N["ABLATION"].split("\n")[-1]); before = cells(rows[-1]); assert before[0].endswith("（最終系統）"), before
N["ABLATION"] = "\n".join(rows[:-1] + ["| " + " | ".join([before[0].replace("（最終系統）", "（版本 95）")] + before[1:]) + " |", "| " + " | ".join([f"**＋{M['STEP97']}（最終系統）**"] + [f"**{x}**" for x in last[1:]]) + " |"])
sys.path.insert(0, str(O47 / "v89nb")); sys.argv = ["x"]
from score89 import V, read
a, b = read(str(O47 / "submission-v95.csv")), read(NEW); diff = sorted((t for t in a if V.K(a[t]) != V.K(b[t])), key=lambda t: int(t[5:]))
N.update(SCORE94=M95["score94"], SCORE95=M95["score95"], SCORE97=M.get("score97", "（尚未上傳）"), NEW95=M95["NEW95"], NEW97=M["NEW97"], DIFF97=len(diff)); json.dump(N, open(OUT97, "w"), ensure_ascii=False, indent=1)
print("different from version 95:", " ".join(t[5:] for t in diff) or "none"); print("\n".join(N["ABLATION"].split("\n")[-3:])); print({k: N[k] for k in ("SCORE95", "SCORE97", "KN89", "CHANGED", "DIFF97", "EXCH", "EXOLD", "EXBETTER", "EXWORSE", "EXBOTH", "EXOPENTEXT", "OWNCH", "V89O", "V89S")})
