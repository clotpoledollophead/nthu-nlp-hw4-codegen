"""E227: every distinct saved program of the labelled tasks (both wordings) and of the 24 affected tasks with its result -> all227.json [[set, task, program, result]]. Run in e226/. Written with Claude."""
import runpy, json
from pathlib import Path
d = runpy.run_path("codes226.py"); V = d["V"]
json.dump([[s, t, c, V.K(o)] for (s, t, c), o in zip(d["jobs"], d["outs"]) if o and not V.none(o)], open(Path(__file__).resolve().parent / "all227.json", "w"))
