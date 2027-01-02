"""Is the test set used exactly as it was given? For each version's notebook source: which descriptions and inputs differ from data/test.jsonl once the notebook has loaded them, and
(for V87) does every prompt contain the original description and only original calls? CPU only, no model runs. Written with Claude."""
import json, os, re, sys, io, contextlib
from pathlib import Path
O = Path(__file__).resolve().parent.parent; D = {r["task_id"]: r for r in map(json.loads, open(O.parent / "data/test.jsonl", encoding="utf-8-sig"))}
def load(src):
    n = {"__name__": "nb"}; os.environ.pop("HW4_REUSE_DIR", None)
    with contextlib.redirect_stdout(io.StringIO()):
        for c in re.split(r"(?m)^# %%", src.read_text())[1:]:
            if c.startswith(" [markdown]"): continue
            if "def sample_coder(" in c: break
            exec(c, n)
    return n
os.chdir(O.parent); os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(O.parent / "data"), HW4_OUTPUT_DIR="/tmp/claude-1037/s/880155380459/scratchpad/orig_text", HF_HUB_OFFLINE="1")
for name in sys.argv[1:]:
    n = load(O / name); T = {r["task_id"]: r for r in n["TASKS"] if r["task_id"] in D}
    p = [t for t in T if T[t]["prompt"] != D[t]["prompt"]]; i = [t for t in T if T[t]["inputs"] != D[t]["inputs"]]
    print(f"{name}: {len(T)} test tasks | descriptions changed: {len(p)} {' '.join(t[5:] for t in p)} | inputs changed: {len(i)}")
    if "v87nb" in name:
        text = lambda m: "\n".join(x["content"] for x in m); bad = {"7B": [], "thinking": []}
        for t, r in T.items():
            for k, f in (("7B", "chat_coder"), ("thinking", "chat_qwen")):
                if D[t]["prompt"].rstrip("\n") not in text(n[f](r)): bad[k].append(t)
        print("   prompts that do not contain the original description word for word:", {k: len(v) for k, v in bad.items()}, "of", len(T))
