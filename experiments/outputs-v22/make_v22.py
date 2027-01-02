"""Build NLP_HW4_NTHU_115065538-22.ipynb from version 21: Seed-Coder samples at T=0.7, top-p 0.95 (was T=1.0, no top-p)."""
# Generative AI usage: written with help from Claude (Anthropic).
import json
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-21.ipynb").read_text())
cells = nb["cells"]


def sub(i, old, new, count=1):
    s = "".join(cells[i]["source"])
    assert s.count(old) == count, (i, old, s.count(old))
    cells[i]["source"] = s.replace(old, new).splitlines(keepends=True)


sub(0, "# Code Generation (version 21: Coder-7B + Seed-Coder-8B)",
    "# Code Generation (version 22: Coder-7B + Seed-Coder-8B at T = 0.7)")
sub(0, "Version 21 keeps version 3's setup and Qwen2.5-Coder-7B-Instruct, and replaces the second voter, Qwen3.5-9B, with Seed-Coder-8B-Instruct.",
    "Version 22 is version 21 (Qwen2.5-Coder-7B-Instruct + Seed-Coder-8B-Instruct) with one change: Seed-Coder samples at T = 0.7 with top-p 0.95 instead of T = 1.0.")
sub(0, "| 1 greedy + 8 sampled | T = 1.0, top-p and top-k off (same as the 7B model) |",
    "| 1 greedy + 8 sampled | T = 0.7, top-p 0.95, top-k off |")
sub(0, "Seed-Coder is a plain Llama model, so it is also faster on a T4 than Qwen3.5-9B's linear-attention layers.",
    "Seed-Coder is a plain Llama model, so it is also faster on a T4 than Qwen3.5-9B's linear-attention layers. "
    "Version 21 scored 0.8950 on the public leaderboard. On the same 131 tasks, Seed-Coder alone at T = 0.7, top-p 0.95 voted "
    "105/131 correct (102/131 at T = 1.0) with a higher single-sample accuracy (73.8% vs 67.3%).")
sub(0, "submission-21.csv", "submission-22.csv")
sub(1, "# Generative AI usage: version 21 (", "# Generative AI usage: version 22 = version 21 with Seed-Coder at T = 0.7. Version 21 (")
sub(3, 'SUBMISSION_PATH = OUTPUT_DIR / "submission-21.csv"', 'SUBMISSION_PATH = OUTPUT_DIR / "submission-22.csv"')
sub(5, """        # Same as the 7B model; this is the setting the 131-task comparison used.
        "sampling": {"temperature": 1.0, "top_p": 1.0, "top_k": 0},""",
    """        # Version 22: T = 0.7, top-p 0.95 (best single-model vote on the 131-task comparison).
        "sampling": {"temperature": 0.7, "top_p": 0.95, "top_k": 0},""")
sub(5, "submission-21.csv is always written", "submission-22.csv is always written")
sub(5, "raw-21_<model>_<split>.jsonl", "raw-22_<model>_<split>.jsonl")
sub(5, 'f"raw-21_{spec[\'tag\']}_{split}.jsonl"', 'f"raw-22_{spec[\'tag\']}_{split}.jsonl"')
sub(12, '(version 21)"', '(version 22)"')
sub(13, "## 6. Write submission-21.csv", "## 6. Write submission-22.csv")
sub(14, 'OUTPUT_DIR / "candidates-21.jsonl"', 'OUTPUT_DIR / "candidates-22.jsonl"')

for c in cells:
    if c["cell_type"] == "code":
        c["outputs"], c["execution_count"] = [], None
text = json.dumps(nb, ensure_ascii=False, indent=1)
for bad in ("-21.csv", "raw-21", "candidates-21", "version 21)\""):
    assert bad not in text, bad
(ROOT / "NLP_HW4_NTHU_115065538-22.ipynb").write_text(text + "\n")
print("wrote NLP_HW4_NTHU_115065538-22.ipynb")
