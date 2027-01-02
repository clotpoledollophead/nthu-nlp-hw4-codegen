"""E284: all thinking prompts of the close pairs (test and both labelled sets, written down by v89nb/collect89.py) in one file, each text once; answered by Qwen3-8B as a second, independent judge. Written with Claude."""
import json, random
from pathlib import Path
H = Path(__file__).resolve().parent; D = {}
for f in [H.parent / f"v89nb/cache/think_all_{m}_g.jsonl" for m in ("test", "orig", "style")]:  # _g = the 37 rules of E316
    D.update({json.loads(l)["id"]: l for l in open(f)})
L = [D[i] for i in sorted(D)]; random.Random(284).shuffle(L); (H / "t_in.jsonl").write_text("".join(L)); print(len(L), "prompts")
