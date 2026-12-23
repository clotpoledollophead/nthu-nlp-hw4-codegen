"""E215 (12-23, user: "you can run different seeds and temperatures and parameters"): the plain prompt of the notebook with other sampling settings, on the 24 known tasks (original
wording) and the 59 labelled tasks whose programs return different results. One file per setting. Written with Claude."""
import sys
sys.path.insert(0, "../e213"); from common213 import *
E = Path(__file__).resolve().parent; lab = list(dict.fromkeys(json.loads(l)["id"].split("|")[1] for l in open(O / "e214/v.jsonl"))); rows = [ROW[t] for t in KNOWN] + [VAL[t] for t in lab]
S = {"s27": dict(temperature=0.6, seed=2027), "t10": dict(temperature=1.0, seed=2028), "t03": dict(temperature=0.3, seed=2029)}
for name, sampling in S.items(): (E / f"{name}.jsonl").write_text("".join(json.dumps({"id": r["task_id"], "messages": g["chat_qwen"](r), "n": 4, "sampling": sampling}) + "\n" for r in rows))
print(len(rows), "tasks x 4 samples,", len(S), "settings")
