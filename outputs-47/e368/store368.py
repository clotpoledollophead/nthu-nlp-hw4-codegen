"""E368: raw_FORM.jsonl -> v89nb/store/plain_FORM@_e368.jsonl with the ids that collect89.py uses (hash of the prompt), so that the notebook with var71.py finds the answers of the job. Written with Claude."""
import hashlib, json; from pathlib import Path
H = Path(__file__).resolve().parent
for form in ("page", "header", "recite"):
    if not (H / f"raw_{form}.jsonl").exists(): continue
    A = {r["id"]: r for r in map(json.loads, open(H / f"raw_{form}.jsonl"))}; out = H.parent / f"v89nb/store/plain_{form}@_e368.jsonl"; n = 0; seen = set()
    with open(out, "w") as f:
        for r in map(json.loads, open(H / f"in_{form}.jsonl")):
            k = hashlib.sha1((r["text"] + "\0").encode()).hexdigest()[:20]
            if r["id"] in A and k not in seen: seen.add(k); n += 1; f.write(json.dumps({"id": k, "texts": A[r["id"]]["texts"]}) + "\n")
    print(form, n, "answers ->", out.name)
