"""Saved answers for V86: V85's (run_gen4) with task 411's answers to the original wording (V80's), because V86 does not explain "camel case". CPU only. Written with Claude."""
import json
from pathlib import Path
H = Path(__file__).resolve().parent; D = H / "reuse86"; D.mkdir(exist_ok=True); T = "MBPP/411"; key = lambda r: r.get("task_id") or r["id"]; own = lambda r: key(r).split("|")[0] == T
for n in ("coder_2026.jsonl", "coder_2027.jsonl", "qwen3_out.jsonl", "repair1_out.jsonl", "repair2_out.jsonl", "qwen35_out.jsonl", "search_out.jsonl", "check_out.jsonl"):
    J = lambda p: [json.loads(l) for l in open(p)]; new = {key(r): r for r in J(H / "run_gen4" / n) if not own(r)}; old = {key(r): r for r in J(H.parent / "v80nb/reuse" / n) if own(r)} if n != "search_out.jsonl" else {}
    (D / n).write_text("".join(json.dumps(r) + "\n" for r in [*new.values(), *old.values()])); print(n, len(new), "+", len(old))
