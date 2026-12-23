"""Collects the saved answers for V88's notebook in reuse88/: V87's files and, renamed to the notebook's ids, the train answers (E209), the plain completions (E233) and the letters (MS prompt).
Files that do not exist yet are reported. Usage: reuse88.py. Written with Claude."""
import json, shutil
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; R = H / "reuse88"; R.mkdir(exist_ok=True); J = lambda p: [json.loads(l) for l in open(p)]
for f in (O / "v87nb/reuse_final").glob("*.jsonl"): shutil.copyfile(f, R / f.name)
def put(name, rows): (R / name).write_text("".join(json.dumps(r) + "\n" for r in rows)); print(name, len(rows))
for new, old in (("coder_train", "a7"), ("qwen3_train", "a3"), ("qwen35_train", "a35")):
    rows = [r for r in J(O / f"e209/{old}.jsonl") if r["id"].startswith("L0|")]; train = {r["task_id"] for r in map(json.loads, open(O.parent / "data/train.jsonl", encoding="utf-8-sig"))}; put(f"{new}_out.jsonl", [{"id": r["id"][3:], "texts": r["texts"], "cut": r.get("cut", [])} for r in rows if r["id"][3:] in train])
for new, old in (("plain", "e233/raw_test_7b"), ("picks_qwen35", "e231/MS_test_q35"), ("picks_qwen3", "e231/MS_test_q3"), ("picks_coder", "e231/MS_test_7b")):
    p = O / f"{old}.jsonl"
    if not p.exists(): print("missing:", p.name); continue
    rows = J(p); x = Path(str(p).replace("/MS_test_", "/MSx_test_"))
    if new != "plain":  # tasks 899 and 907 were asked again with the notebook's own options (extra88.py)
        again = {r["id"]: r for r in J(x)} if x.exists() else {}; rows = [again.get(r["id"], r) for r in rows]; print("  asked again:", len(again), "of 16")
    put(f"{new}_out.jsonl", [{"id": r["id"].split("|")[-1], "texts": r["texts"]} if new == "plain" else {"id": "|".join(r["id"].split("|")[3:]), "p": r["p"]} for r in rows])
