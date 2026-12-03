"""Build NLP_HW4_NTHU_115065538-21.ipynb from the version-3 notebook: Qwen3.5-9B -> Seed-Coder-8B-Instruct."""
# Generative AI usage: written with help from Claude (Anthropic).
import json
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text())
cells = nb["cells"]


def sub(i, old, new, count=1):
    s = "".join(cells[i]["source"])
    assert s.count(old) == count, (i, old, s.count(old))
    s = s.replace(old, new)
    cells[i]["source"] = s.splitlines(keepends=True)


# 0: title and description
s = "".join(cells[0]["source"])
setup = s[s.index("**Setup:**"):]
cells[0]["source"] = ("""# Code Generation (version 21: Coder-7B + Seed-Coder-8B)

Version 21 keeps version 3's setup and Qwen2.5-Coder-7B-Instruct, and replaces the second voter, Qwen3.5-9B, with Seed-Coder-8B-Instruct. **Both models are inference-only**; nothing is trained.

| Model | Answers per task | Decoding |
|---|---|---|
| [Qwen2.5-Coder-7B-Instruct](https://www.kaggle.com/models/qwen-lm/qwen2.5-coder/Transformers/7b-instruct) | 1 greedy + 8 sampled | T = 1.0, top-p and top-k off (report Exp. 3) |
| [Seed-Coder-8B-Instruct](https://huggingface.co/ByteDance-Seed/Seed-Coder-8B-Instruct) | 1 greedy + 8 sampled | T = 1.0, top-p and top-k off (same as the 7B model) |

Both models get the same system prompt and the same three few-shot examples from `train.jsonl` (report Exp. 2). All 18 answers per task are executed and voted on together. The model whose greedy answer scores higher on dev goes first in the candidate list, so its answers win ties; on equal dev scores the 7B model goes first.

Why: on 131 labeled MBPP tasks (31 dev + 100 training tasks that are not few-shot examples), Seed-Coder-8B alone voted 102/131 correct, more than version 3's two models together (98/131). Voting over saved candidates, Coder-7B + Seed-Coder-8B reached 105/131 (dev 25/31 vs 24/31). Seed-Coder is a plain Llama model, so it is also faster on a T4 than Qwen3.5-9B's linear-attention layers.

""" + setup.replace("submission-3.csv", "submission-21.csv")
                      .replace("about 15 GB + 18 GB in fp16", "about 15 GB + 16.5 GB in fp16")).splitlines(keepends=True)

# 1: install cell comment
sub(1, """# Generative AI usage: version 3 (Qwen2.5-Coder-7B-Instruct + Qwen3.5-9B, sequential model loading,
# the rule checks and cross-model execution voting) was written with help from Claude (Anthropic),
# building on the version-1 notebook that was also written with Claude's help.""",
    """# Generative AI usage: version 21 (Qwen2.5-Coder-7B-Instruct + Seed-Coder-8B-Instruct, sequential model
# loading, the rule checks and cross-model execution voting) was written with help from Claude (Anthropic),
# building on the version-3 and version-1 notebooks that were also written with Claude's help.""")
sub(1, "# Qwen3.5 needs Transformers 5.x (4.47 does not know the qwen3_5 architecture). Use Kaggle's PyTorch.",
    "# Same pinned Transformers as version 3. Use Kaggle's PyTorch.")

sub(3, 'SUBMISSION_PATH = OUTPUT_DIR / "submission-3.csv"', 'SUBMISSION_PATH = OUTPUT_DIR / "submission-21.csv"')

sub(4, "2 models: Qwen2.5-Coder-7B-Instruct and Qwen3.5-9B.", "2 models: Qwen2.5-Coder-7B-Instruct and Seed-Coder-8B-Instruct.")
sub(4, " Qwen3.5-9B has 9.65B parameters including its vision encoder; only its text model is loaded here.",
    " Seed-Coder-8B-Instruct has 8.25B parameters.")

# 5: model specs and file names
sub(5, """    {
        "tag": "qwen3.5-9b", "hub_name": "Qwen/Qwen3.5-9B",
        "require": [r"3[._-]?5", r"9b"], "exclude": [r"coder"],
        # Non-thinking mode: the answer is code only, without a <think> reasoning block.
        "template_kwargs": {"enable_thinking": False},
        "n_samples": 8, "batch_size": 2,
        # Qwen's recommended sampling settings for Qwen3.5 in non-thinking mode.
        "sampling": {"temperature": 0.7, "top_p": 0.8, "top_k": 20},
    },""", """    {
        "tag": "seed-coder-8b", "hub_name": "ByteDance-Seed/Seed-Coder-8B-Instruct",
        "require": [r"seed", r"coder", r"8b"], "exclude": [r"reasoning", r"base"],
        "template_kwargs": {},
        "n_samples": 8, "batch_size": 4,
        # Same as the 7B model; this is the setting the 131-task comparison used.
        "sampling": {"temperature": 1.0, "top_p": 1.0, "top_k": 0},
    },""")
sub(5, "submission-3.csv is always written", "submission-21.csv is always written")
sub(5, "raw-3_<model>_<split>.jsonl", "raw-21_<model>_<split>.jsonl")
sub(5, 'f"raw-3_{spec[\'tag\']}_{split}.jsonl"', 'f"raw-21_{spec[\'tag\']}_{split}.jsonl"')
sub(5, "    # AutoModelForCausalLM loads only the text model of Qwen3.5 (no vision encoder).\n", "")

sub(10, "# Qwen3.5 can still emit a <think>...</think> block; drop it before extracting the code.",
    "# Drop any <think>...</think> block before extracting the code (kept from version 3; harmless here).")

sub(11, "to see whether the 9B model helps.", "to see whether Seed-Coder-8B helps.")
sub(12, '(version 3)"', '(version 21)"')

sub(13, "## 6. Write submission-3.csv", "## 6. Write submission-21.csv")
sub(14, 'OUTPUT_DIR / "candidates-3.jsonl"', 'OUTPUT_DIR / "candidates-21.jsonl"')
sub(14, "adding the 9B model changed", "adding Seed-Coder-8B changed")

for c in cells:
    if c["cell_type"] == "code":
        c["outputs"], c["execution_count"] = [], None
text = json.dumps(nb, ensure_ascii=False, indent=1)
for bad in ("Qwen3.5", "9B", "9b", "raw-3", "-3.csv", "candidates-3"):
    if bad in text:
        print("still mentions", bad, [l.strip()[:120] for l in text.splitlines() if bad in l])
(ROOT / "NLP_HW4_NTHU_115065538-21.ipynb").write_text(text + "\n")
print("wrote NLP_HW4_NTHU_115065538-21.ipynb")
