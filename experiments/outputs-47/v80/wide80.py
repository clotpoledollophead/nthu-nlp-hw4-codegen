"""Which tasks a wider wording rule for the search step would match, with V77's answers. Written with Claude."""
import csv, json, re, sys
from pathlib import Path
O = Path(__file__).resolve().parents[1]; csv.field_size_limit(10**9)
g = {"__name__": "x", "__file__": str(O / "v47/search80.py")}
exec(compile((O / "v47/search80.py").read_text().split('if __name__ == "__main__" and sys.argv[1] == "prep"')[0], "s", "exec"), g)
WIDE = re.compile(r"\b(min(imum)?|fewest|least|smallest|max(imum)?|most|largest|longest|shortest)\b", re.I)
F = {r["task_id"]: r["outputs"] for r in csv.DictReader(open(O / "submission-v77.csv"))}
A = {}
for r in g["g"]["TRAIN"] + g["g"]["DEV"] + g["g"]["TASKS"]:
    d = r["prompt"].split("\n\nImplement")[0]; t = r["task_id"]
    d = "Write a function to " + re.sub(r"^Write a (python )?function to ", "", g["RW"][t]) if t in g["RW"] and r.get("code") else d
    A[t] = (r, " ".join(d.split()))
if __name__ == "__main__":
    for t, (r, d) in A.items():
        if WIDE.search(d): print("L" if r.get("code") else "T", "*" if t in g["rows"] else " ", t[5:], d[:170], "|", F.get(t, "")[:50])
