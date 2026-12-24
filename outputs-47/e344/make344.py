"""E344: the same quick comparisons, asked to another model of the pipeline. Up to now every comparison without hidden reasoning (J: with the chosen rules, for exact descriptions also without them; EP: with 12 precedents, E338) is answered by Qwen3.5-9B, and answers of
one model repeat the same mistakes (E318). Here Qwen3-8B (and, on the labelled tasks, Coder-7B) reads exactly the same prompts. Input: the prompts written down by v89nb/collect89.py (cache/dump_STEP_MODE_TAG.jsonl). Files: in344_1.jsonl (labelled tasks, exact test
descriptions), in344_2.jsonl (short test descriptions), in344_3.jsonl (practice set, as soon as it exists). Usage: make344.py 1|2|3. Written with Claude."""
import json, sys
from pathlib import Path
H = Path(__file__).resolve().parent; C = H.parent / "v89nb/cache"; J = lambda f: [json.loads(l) for l in open(C / f)] if (C / f).exists() else []
own = json.load(open(H.parent / "v89nb/own89.json")); step = sys.argv[1]; D = {}
def add(file, keep=lambda t: True):
    n = len(D); [D.setdefault(r["id"], r["messages"]) for r in J(file) if keep(r["key"].split("|")[0])]; print(f"{file}: {len(D) - n} prompts")
if step == "1": [add(f"dump_{s}_{m}.jsonl") for s, m in (("with_rules", "orig_n92"), ("without_rules", "orig_n92"), ("with_precedents", "orig_pr"), ("with_rules", "style_n92"), ("without_rules", "style_n92"))]; (H / "labelled.txt").write_text(f"{len(D)}\n"); [add(f"dump_{s}_test_n92.jsonl", lambda t: not own[t]) for s in ("with_rules", "without_rules")]
if step == "2": [add(f"dump_{s}_test_{x}.jsonl", lambda t: own[t]) for s, x in (("with_rules", "n92"), ("without_rules", "n92"), ("with_precedents", "pr"))]
if step == "3": [add(f"dump_{s}_short2_{x}.jsonl") for s, x in (("with_rules", "x"), ("without_rules", "x"), ("with_precedents", "xpr"))]
(H / f"in344_{step}.jsonl").write_text("".join(json.dumps({"id": i, "messages": m}) + "\n" for i, m in D.items())); print(len(D), "prompts")
