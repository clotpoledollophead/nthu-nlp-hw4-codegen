"""Joins the missing prompts of the test and the two labelled sets (same text = asked once). Thinking prompts are shuffled, so that both halves take equally long. Written with Claude."""
import json, random
from pathlib import Path
H = Path(__file__).resolve().parent / "todo"; [f.unlink() for f in H.glob("*.jsonl") if f.stem.split("_")[0] not in ("test", "orig", "style")]; D = {}
for f in sorted(H.glob("*.jsonl")): m, n = f.stem.split("_", 1); D.setdefault(n, {}).update({json.loads(l)["id"]: l for l in open(f)})
for n, d in D.items(): L = sorted(d.items()); random.Random(89).shuffle(L) if n == "think" else None; (H / f"{n}.jsonl").write_text("".join(l for _, l in L))
print("prompts to answer:", {n: len(d) for n, d in D.items()})
