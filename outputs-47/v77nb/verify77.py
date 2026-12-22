"""Checks of a finished V77 notebook: executed without errors, same CSV as the leaderboard file, report template untouched, private score
blank, no placeholders. Usage: python verify77.py NOTEBOOK. Written with Claude."""
import json, subprocess, sys
from pathlib import Path
H = Path(__file__).resolve().parent; ROOT = H.parents[1]; nb = json.load(open(sys.argv[1])); src = lambda c: "".join(c["source"])
code = [c for c in nb["cells"] if c["cell_type"] == "code"]
orig = json.loads(subprocess.run(["git", "show", "4f74a01:NLP_HW4_NTHU_115065538.ipynb"], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
template = next(src(c) for c in orig["cells"] if "Kaggle username" in src(c)).split("\n"); report = src(nb["cells"][-1]).split("\n")
it = iter(report); kept = all(any(l == t or (t and l.startswith(t)) for l in it) for t in template)  # every template line, in order
text = "\n".join(src(c) for c in nb["cells"]) + json.dumps([c.get("outputs") for c in code])
private = [l for l in report if l.startswith("Your private leaderboard score:")]
checks = {
    "code cells executed in order": [c["execution_count"] for c in code] == list(range(1, len(code) + 1)),
    "no error output": not any(o["output_type"] == "error" for c in code for o in c["outputs"]),
    "code is nb77_src.py": all(src(c).strip() in (H / "nb77_src.py").read_text() for c in code),
    "CSV identical to submission-v77.csv": (H / "run_nb/submission.csv").read_bytes() == (H.parent / "submission-v77.csv").read_bytes(),
    f"all {len(template)} template lines kept in order": kept,
    "private score left blank": private == ["Your private leaderboard score:"],
    "public score 0.9700": "Your public leaderboard score: 0.9700" in report,
    "no placeholders": "@@" not in text,
    "no e-mail address": "@gmail" not in text,
}
for k, v in checks.items(): print("OK  " if v else "FAIL", k)
sys.exit(not all(checks.values()))
