"""E366: out366.jsonl -> v89nb/store/last_line@_e366.jsonl, with the ids that collect89.py uses (hash of the prompt: question and own text). Written with Claude."""
import hashlib, json; from pathlib import Path
H = Path(__file__).resolve().parent; P = {r["id"]: r["p"] for r in map(json.loads, open(H / "out366.jsonl"))}
src = (H.parent / "v89nb/collect89.py").read_text(); line = next(l for l in src.split("\n") if l.startswith("text = ") or l.startswith("def text")); ns = {"json": json, "hashlib": hashlib}; exec(line, ns); mark = lambda r: hashlib.sha1(ns["text"](r).encode()).hexdigest()[:20]
rows = [r for r in map(json.loads, open(H / "in366.jsonl")) if r["id"] in P]; out = H.parent / "v89nb/store/last_line@_e366.jsonl"
out.write_text("".join(json.dumps({"id": mark({"messages": r["messages"], "text": r["text"]}), "p": P[r["id"]]}) + "\n" for r in rows)); print(len(rows), "completed last lines ->", out.name)
