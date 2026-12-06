"""Build NLP_HW4_NTHU_115065538-27.ipynb from version 26: version 21's two models, plain vote and version 24's repair,
with one change: Qwen2.5-Coder-7B-Instruct writes a short self-planning plan before its code (report E76; Jiang et al.,
TOSEM 2024). Seed-Coder-8B-Instruct keeps version 21's prompt and its original few-shot examples (V26's test-style
example descriptions are dropped)."""
# Generative AI usage: written with help from Claude (Anthropic).
import json
import re
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-26.ipynb").read_text())
cells = nb["cells"]


def text(i):
    return "".join(cells[i]["source"])


def put(i, s):
    cells[i]["source"] = s.splitlines(keepends=True)


def sub(i, old, new, count=1):
    s = text(i)
    assert s.count(old) == count, (i, old[:80], s.count(old))
    put(i, s.replace(old, new))


# 0: title and description
s0 = text(0)
keep = s0[s0.index("| Model | Answers per task |"):]
put(0, """# Code Generation (version 27: Seed-Coder-8B + Coder-7B with self-planning, vote and repair)

Version 27 uses version 21's two models (Seed-Coder-8B-Instruct + Qwen2.5-Coder-7B-Instruct, 1 greedy + 8 sampled answers each), version 21's plain execution vote and version 24's repair. **Both models are inference-only**; nothing is trained and no other model is used. One thing is new:

**Self-planning for Coder-7B.** Coder-7B first writes a few numbered plan steps in plain language and then the function (self-planning prompting, Jiang et al. 2024). Its three few-shot examples (the same `train.jsonl` tasks as before) show a short plan before their unchanged reference code. Seed-Coder-8B keeps version 21's prompt, because planning made it worse. On 131 labelled tasks (31 dev + 100 training tasks that are not few-shot examples):

| | Coder-7B alone (vote) | Seed-Coder-8B alone (vote) | Both models, plain vote (300 paired draws) |
|---|---|---|---|
| version 21 prompt | 94.0 | 102.3 | 101.0 |
| self-planning prompt | 102.0 | 98.0 | — |
| Seed-Coder: version 21 prompt, Coder-7B: self-planning (this version) | | | 102.6 (+1.6; better in 212 draws, worse in 50) |

Structured chain-of-thought (Li et al. 2025) lowered both the combined vote and Seed-Coder's score, so it is not used.

**Repair when nothing runs (from version 24).** If none of a task's 18 answers runs on its inputs, each model sees its first answer, the real calls and the error message and writes a corrected function (1 greedy + 8 sampled). This only changes tasks whose answer would otherwise be empty.

""" + keep)
sub(0, "submission-26.csv", "submission-27.csv")
sub(0, "Both models get the same system prompt and the same three few-shot examples from `train.jsonl` (report Exp. 2). "
       "All 18 answers per task are executed and voted on together. The model whose greedy answer scores higher on dev "
       "goes first in the candidate list, so its answers win ties; on equal dev scores the 7B model goes first.",
    "Both models get the same three few-shot examples from `train.jsonl` (report Exp. 2); Coder-7B's system prompt "
    "and examples add the plan. All 18 answers per task are executed and voted on together. Seed-Coder-8B's answers "
    "go first in the candidate list, so they win ties (as in version 21 and in the 131-task comparison).")
put(0, text(0).rstrip("\n") + """

**References.**
- X. Jiang, Y. Dong, L. Wang, Z. Fang, Q. Shang, G. Li, Z. Jin, W. Jiao. Self-planning Code Generation with Large Language Models. ACM TOSEM, 2024. https://arxiv.org/abs/2303.06689
- J. Li, G. Li, Y. Li, Z. Jin. Structured Chain-of-Thought Prompting for Code Generation. ACM TOSEM, 2025. https://arxiv.org/abs/2305.06599 (tested, not used)
- E. Wang et al. Planning in Natural Language Improves LLM Search for Code Generation. ICLR 2025. https://arxiv.org/abs/2409.03733 (motivation: plans make the answers more diverse)
""")

sub(1, "# Generative AI usage: version 26 = version 21 plus test-style few-shot descriptions and version 24's repair; ",
    "# Generative AI usage: Claude (Anthropic) was used to retrieve related papers and for code assistance.\n"
    "# Version 27 = version 21 plus self-planning for Coder-7B and version 24's repair (no test-style descriptions);\n"
    "# version 26 = version 21 plus test-style few-shot descriptions and version 24's repair; ")
sub(3, 'SUBMISSION_PATH = OUTPUT_DIR / "submission-26.csv"', 'SUBMISSION_PATH = OUTPUT_DIR / "submission-27.csv"')

# 5: prompts per model
sub(5, "so submission-26.csv is always written.", "so submission-27.csv is always written.")
sub(5, "raw-26_", "raw-27_", 2)
s5 = text(5)
s5, n = re.subn(r"# Version 26 \(report E74\).*?         for shot in SHOTS\]\n", "", s5, flags=re.DOTALL)
assert n == 1
put(5, s5)
sub(5, '''        "tag": "coder-7b", "hub_name": "Qwen/Qwen2.5-Coder-7B-Instruct",
        "require": [r"coder", r"7b", r"instruct"], "exclude": [],
        "template_kwargs": {},''', '''        "tag": "coder-7b", "hub_name": "Qwen/Qwen2.5-Coder-7B-Instruct",
        "require": [r"coder", r"7b", r"instruct"], "exclude": [],
        "template_kwargs": {},
        # Version 27 (report E76): self-planning prompt; the plan needs more tokens before the code.
        "prompt": "plan", "max_new_tokens": 768,''')
sub(5, '''print("Few-shot examples:", [shot["task_id"] for shot in SHOTS])
''', '''print("Few-shot examples:", [shot["task_id"] for shot in SHOTS])

# Version 27, self-planning (Jiang et al., TOSEM 2024, https://arxiv.org/abs/2303.06689) for Coder-7B only:
# a few numbered plan steps in plain language, then the code. The plans of the three few-shot examples describe
# their unchanged reference solutions from train.jsonl.
# Generative AI usage: these three example plans were written with help from Claude (Anthropic).
PLAN_SYSTEM_PROMPT = (
    "First write a short plan: a few numbered steps in plain language. Then write the Python function in one "
    "```python code block. Define the requested function with its exact name. Include any required standard-library "
    "imports. Follow all rules and edge cases. Do not include a docstring, test or explanation after the code."
)
SHOT_PLANS = {
    "MBPP/623": "1. Raise every number in the list to the power n.\\n2. Return the new list.",
    "MBPP/728": "1. Add the items at the same position of the two lists.\\n2. Return the list of sums.",
    "MBPP/757": "1. For every string, look at it and every later string (including itself).\\n"
                "2. Count the pairs where the later string is the first string reversed.\\n3. Return the count.",
}
assert set(SHOT_PLANS) == {shot["task_id"] for shot in SHOTS}, "the plans belong to the version 21 examples"
''')
sub(5, '''def chat_messages(row):
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for shot in SHOTS:
        messages.append({"role": "user", "content": shot["prompt"]})
        messages.append({"role": "assistant", "content": format_answer(shot["code"])})''',
    '''def chat_messages(row, spec=None):
    plan = spec is not None and spec.get("prompt") == "plan"
    messages = [{"role": "system", "content": PLAN_SYSTEM_PROMPT if plan else SYSTEM_PROMPT}]
    for shot in SHOTS:
        answer = format_answer(shot["code"])
        if plan:
            answer = SHOT_PLANS[shot["task_id"]] + "\\n\\n" + answer
        messages.append({"role": "user", "content": shot["prompt"]})
        messages.append({"role": "assistant", "content": answer})''')
sub(5, "do_sample=False, max_new_tokens=MAX_NEW_TOKENS,",
    'do_sample=False, max_new_tokens=spec.get("max_new_tokens", MAX_NEW_TOKENS),')
sub(5, "prompts = [tokenizer.apply_chat_template(chat_messages(row), tokenize=False",
    "prompts = [tokenizer.apply_chat_template(chat_messages(row, spec), tokenize=False")

# 7: local runs may reuse version 21's Seed-Coder answers (same prompt and seed) and generate only Coder-7B
sub(7, '''    if reuse:''', '''    reuse_tags = os.environ.get("HW4_REUSE_TAGS")  # local runs only: reuse just these models, e.g. "seed-coder-8b"
    if reuse and reuse_tags and spec["tag"] not in reuse_tags.split(","):
        reuse = None
    if reuse:''')

# 12: fixed tie-break order (Seed-Coder first), as in version 21 and in the E76 comparison
sub(12, "    ORDER = sorted(ORDER, key=lambda tag: -greedy_scores[tag])",
    "    # Version 27: Seed-Coder first, as in version 21 and in the E76 comparison (Coder-7B's planned greedy\n"
    "    # answers may now tie Seed-Coder's on dev).\n"
    '    ORDER = ["seed-coder-8b", "coder-7b"]')

# 14: repair keeps each model's own prompt
sub(14, "def repair_messages(row, code):", "def repair_messages(row, code, spec=None):")
sub(14, "    return chat_messages(row) + [{\"role\": \"assistant\", \"content\": format_answer(code)},",
    "    return chat_messages(row, spec) + [{\"role\": \"assistant\", \"content\": format_answer(code)},")
sub(14, "apply_chat_template(repair_messages(row, code), tokenize=False",
    "apply_chat_template(repair_messages(row, code, spec), tokenize=False")
sub(14, "predictions-26_", "predictions-27_")
sub(14, "repairs-26.jsonl", "repairs-27.jsonl")
sub(14, 'report(f"plain vote with repair (version 26)"', 'report(f"plain vote with repair (version 27)"')
sub(14, "# version 26: no output prediction", "# versions 26-27: no output prediction")
sub(14, "# version 26: plain vote", "# versions 26-27: plain vote")
sub(14, "jobs = []  # version 26:", "jobs = []  # versions 26-27:")

# 15/16: submission
sub(15, "submission-26.csv", "submission-27.csv")
sub(16, "candidates-26.jsonl", "candidates-27.jsonl")

for i, c in enumerate(cells):
    if c["cell_type"] == "code" and "26" in re.sub(r"\d{3,}", "", text(i)):
        print("check cell", i, [l for l in text(i).splitlines() if "26" in re.sub(r"\d{3,}", "", l)])

out = ROOT / "NLP_HW4_NTHU_115065538-27.ipynb"
with out.open("w") as f:
    json.dump(nb, f, ensure_ascii=False, indent=1)
    f.write("\n")
print("wrote", out)
