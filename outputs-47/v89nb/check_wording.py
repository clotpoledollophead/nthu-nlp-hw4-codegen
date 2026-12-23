"""Checks the notebook's wording step (step_wording.py) against the measured scores (e247/word_7b.json): same worker text, same input, run on the GPU. Usage: check_wording.py make | compare. Written with Claude."""
import json, re, sys
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; J = lambda p: [json.loads(l) for l in open(O.parent / "data" / p)]; s = (H / "step_wording.py").read_text()
if sys.argv[1] == "make":
    worker = s.split("WORDING_WORKER = r'''")[1].split("'''\n(OUTPUT_DIR")[0]; (H / "wording_worker.py").write_text(worker); ns = {"re": re}; exec("def description(row):" + s.split("def description(row):")[1].split("\n\n\n")[0], ns)
    json.dump({"own": {r["task_id"]: ns["description"](r) for f in ("train.jsonl", "dev.jsonl") for r in J(f)}, "test": {r["task_id"]: ns["description"](r) for r in J("test.jsonl")}}, open(H / "wording_in.json", "w")); print("written")
else:
    logs = json.load(open(H / "wording_out.json")); old = json.load(open(O / "e247/word_7b.json")); m = lambda v: sum(v) / len(v); new = {t: m(v["own"]) - m(v["test"]) for t, v in logs.items() if v["own"] and v["test"]}; d = [abs(new[t] - (old[t][0] - old[t][1])) for t in old]
    own = {r["task_id"] for f in ("train.jsonl", "dev.jsonl") for r in J(f)}; h = sorted(new[t] for t in own if t in new); cut = h[len(h) // 10]; lm = json.load(open(O / "e247/split247lm.json")); a = {t for t in new if t not in own and new[t] >= cut}; b = set(lm["own"]); print(len(new), "scores, largest difference", max(d), "| border", round(cut, 4), "measured", round(lm["cut"], 4), "| own wording", len(a), "measured", len(b), "different:", sorted(a ^ b))
