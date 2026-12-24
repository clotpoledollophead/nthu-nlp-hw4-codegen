"""E308: a first entry "short2" in v89nb/cache/lab89.json (prompts only, no programs yet), so that the plain completions of step 8, which need only the prompts, can run before the vote. run308.py vote fills in the rest.
Usage: pre308.py [FOLDER with data/test.jsonl]. Written with Claude."""
import csv, json, os, shutil, sys
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; D = Path(sys.argv[1]) if len(sys.argv) > 1 else H; csv.field_size_limit(10 ** 9); F = O / "v89nb/cache/lab89.json"; S = json.load(open(F))
if "short2" not in S: shutil.copyfile(F, O / "v89nb/cache/lab89_before308.json")
old = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(O / "submission-v89.csv"))}
S["short2"] = {r["task_id"]: {"prompt": r["prompt"], "answer": [], "ref": old[r["task_id"]], "c7": [], "q3": [], "q3first": [], "q35": []} for r in map(json.loads, open(D / "data/test.jsonl"))}
t = F.with_suffix(".new"); t.write_text(json.dumps(S)); os.replace(t, F); print(len(S["short2"]), "practice tasks, prompts only")
