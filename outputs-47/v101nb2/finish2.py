"""Last step of the hand-in: makes NLP_HW4_NTHU_115065538.zip with nothing but the notebook in it, and checks it. With a score as argument it first writes this number behind "Your private leaderboard score:" in the report; nothing else in the
notebook changes. The number comes from Kaggle after the competition has closed, never from an estimate.
Usage: python3 finish2.py              only the zip
       python3 finish2.py 0.9xxx       private score, then the zip      (env ROOT: another folder, for a test). Written with Claude."""
import json, os, re, sys, zipfile
from pathlib import Path
ROOT = Path(os.environ.get("ROOT", Path(__file__).resolve().parents[2])); NAME = "NLP_HW4_NTHU_115065538"; NB = ROOT / f"{NAME}.ipynb"; ZIP = ROOT / f"{NAME}.zip"; LABEL = "Your private leaderboard score:"
raw = NB.read_text(encoding="utf-8"); before = json.loads(raw)
if len(sys.argv) > 1:
    score = sys.argv[1]; assert re.fullmatch(r"[01]\.\d{3,5}", score), f"not a score: {score}"
    line = re.compile(r'("' + re.escape(LABEL) + r')[ 0-9.]*(\\n",)'); assert len(line.findall(raw)) == 1, "the line has to be there exactly once"
    raw = line.sub(lambda m: f"{m[1]} {score}{m[2]}", raw); NB.write_text(raw, encoding="utf-8"); after = json.loads(raw)
    a, b = (["".join(c["source"]).split("\n") for c in x["cells"]] for x in (before, after)); changed = [(k, p, q) for k, (x, y) in enumerate(zip(a, b)) for p, q in zip(x, y) if p != q]
    assert len(a) == len(b) and all(len(x) == len(y) for x, y in zip(a, b)) and len(changed) <= 1 and [c.get("outputs") for c in before["cells"]] == [c.get("outputs") for c in after["cells"]]; print("changed line:", changed)
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z: z.write(NB, NB.name)
with zipfile.ZipFile(ZIP) as z: assert z.testzip() is None and z.namelist() == [NB.name] and z.read(NB.name) == NB.read_bytes()
print(ZIP.name, ZIP.stat().st_size, "bytes, holds only", NB.name, NB.stat().st_size, "bytes;", next(l for l in "".join(json.loads(NB.read_text(encoding="utf-8"))["cells"][-1]["source"]).split("\n") if l.startswith(LABEL)))
