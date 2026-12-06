"""Build NLP_HW4_NTHU_115065538-28.ipynb from version 27: the same pipeline, but Coder-7B first writes example calls
with their expected results (test-driven style, report E78) instead of a self-planning plan. Seed-Coder-8B keeps
version 21's prompt."""
# Generative AI usage: written with help from Claude (Anthropic).
import json
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-27.ipynb").read_text())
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
keep = s0[s0.index("**Repair when nothing runs (from version 24).**"):]
put(0, """# Code Generation (version 28: Seed-Coder-8B + Coder-7B with example calls first, vote and repair)

Version 28 uses version 21's two models (Seed-Coder-8B-Instruct + Qwen2.5-Coder-7B-Instruct, 1 greedy + 8 sampled answers each), version 21's plain execution vote and version 24's repair. **Both models are inference-only**; nothing is trained and no other model is used. One thing is new:

**Example calls before the code for Coder-7B.** Coder-7B first writes two or three example calls of the function with the results the description implies (lines starting with `Example:`), then the function. This follows the test-first idea of test-driven prompting and ClarifyGPT (Mu et al. 2024), but the model writes its own examples; no test from the data is shown. Its three few-shot examples (the same `train.jsonl` tasks as before) show two such lines before their unchanged reference code. Seed-Coder-8B keeps version 21's prompt, because the same prompt made it worse. On 131 labelled tasks (31 dev + 100 training tasks that are not few-shot examples):

| Coder-7B prompt (Seed-Coder keeps version 21's) | Coder-7B alone (vote) | Both models, plain vote (300 paired draws) |
|---|---|---|
| version 21 prompt | 94.0 | 101.0 |
| self-planning (version 27) | 102.0 | 102.6 (+1.6; better in 212 draws, worse in 50) |
| example calls first (this version) | 102.5 | 105.1 (+4.1; better in 293 draws, worse in 3) |

Seed-Coder-8B with example calls first: 97.5 alone (version 21 prompt: 102.3). Structured chain-of-thought (Li et al. 2025) and modular prompts lowered or did not raise the combined vote.

""" + keep)
sub(0, "submission-27.csv", "submission-28.csv")
sub(0, "Coder-7B's system prompt and examples add the plan.", "Coder-7B's system prompt and examples add the example calls.")
s0 = text(0)
s0 = s0[:s0.index("**References.**")] + """**References.**
- F. Mu et al. ClarifyGPT: A Framework for Enhancing LLM-Based Code Generation via Requirements Clarification. FSE 2024. https://arxiv.org/abs/2310.10996
- X. Jiang et al. Self-planning Code Generation with Large Language Models. ACM TOSEM, 2024. https://arxiv.org/abs/2303.06689 (version 27)
- J. Li, G. Li, Y. Li, Z. Jin. Structured Chain-of-Thought Prompting for Code Generation. ACM TOSEM, 2025. https://arxiv.org/abs/2305.06599 (tested, not used)
"""
put(0, s0)

sub(1, "# Version 27 = version 21 plus self-planning for Coder-7B and version 24's repair (no test-style descriptions);\n",
    "# Version 28 = version 21 plus example calls before the code for Coder-7B and version 24's repair;\n"
    "# version 27 = version 21 plus self-planning for Coder-7B and version 24's repair (no test-style descriptions);\n")
sub(3, 'SUBMISSION_PATH = OUTPUT_DIR / "submission-27.csv"', 'SUBMISSION_PATH = OUTPUT_DIR / "submission-28.csv"')

# 5: Coder-7B's prompt
sub(5, "so submission-27.csv is always written.", "so submission-28.csv is always written.")
sub(5, "raw-27_", "raw-28_", 2)
sub(5, "        # Version 27 (report E76): self-planning prompt; the plan needs more tokens before the code.\n"
       '        "prompt": "plan", "max_new_tokens": 768,',
    "        # Version 28 (report E78): example calls before the code; they need more tokens before the code.\n"
    '        "prompt": "examples", "max_new_tokens": 768,')
s5 = text(5)
a = s5.index("# Version 27, self-planning")
b = s5.index('assert set(SHOT_PLANS)')
b = s5.index("\n", b) + 1
put(5, s5[:a] + '''# Version 28 (report E78), for Coder-7B only: the model first writes two or three example calls with the results
# the description implies (test-first, as in test-driven prompting and ClarifyGPT, Mu et al., FSE 2024,
# https://arxiv.org/abs/2310.10996), then the code. No test from the data is shown; the model writes its own.
# The example lines of the three few-shot examples are calls of their unchanged reference solutions from train.jsonl.
# Generative AI usage: these three example answers were written with help from Claude (Anthropic).
REASON_SYSTEM_PROMPT = (
    "First write two or three example calls of the function with the exact results the description implies, as plain "
    "lines starting with Example: (no code block). Then write the Python function in one ```python code block. Define "
    "the requested function with its exact name. Include any required standard-library imports. Follow all rules and "
    "edge cases. Do not include a docstring, test or explanation after the code."
)
SHOT_REASONS = {
    "MBPP/623": "Example: nth_nums([1, 2, 3], 2) == [1, 4, 9]\\nExample: nth_nums([10, 20], 3) == [1000, 8000]",
    "MBPP/728": "Example: sum_list([10, 20, 30], [15, 25, 35]) == [25, 45, 65]\\n"
                "Example: sum_list([1, 2], [5, 6]) == [6, 8]",
    "MBPP/757": "Example: count_reverse_pairs([\\"best\\", \\"tseb\\", \\"for\\"]) == 1\\n"
                "Example: count_reverse_pairs([\\"geeks\\", \\"skeeg\\", \\"best\\", \\"tseb\\"]) == 2",
}
assert set(SHOT_REASONS) == {shot["task_id"] for shot in SHOTS}, "the examples belong to the version 21 few-shot tasks"
''' + s5[b:])
sub(5, '''    plan = spec is not None and spec.get("prompt") == "plan"
    messages = [{"role": "system", "content": PLAN_SYSTEM_PROMPT if plan else SYSTEM_PROMPT}]''',
    '''    reason = spec is not None and spec.get("prompt") == "examples"
    messages = [{"role": "system", "content": REASON_SYSTEM_PROMPT if reason else SYSTEM_PROMPT}]''')
sub(5, '''        if plan:
            answer = SHOT_PLANS[shot["task_id"]] + "\\n\\n" + answer''',
    '''        if reason:
            answer = SHOT_REASONS[shot["task_id"]] + "\\n\\n" + answer''')

sub(12, "# Version 27: Seed-Coder first", "# Versions 27-28: Seed-Coder first")
sub(12, "and in the E76 comparison (Coder-7B's planned greedy", "and in the E76/E78 comparisons (Coder-7B's new greedy")

sub(14, "predictions-27_", "predictions-28_")
sub(14, "repairs-27.jsonl", "repairs-28.jsonl")
sub(14, 'report(f"plain vote with repair (version 27)"', 'report(f"plain vote with repair (version 28)"')
sub(14, "# versions 26-27: no output prediction", "# versions 26-28: no output prediction")
sub(14, "# versions 26-27: plain vote", "# versions 26-28: plain vote")
sub(14, "jobs = []  # versions 26-27:", "jobs = []  # versions 26-28:")
sub(15, "submission-27.csv", "submission-28.csv")
sub(16, "candidates-27.jsonl", "candidates-28.jsonl")

for i, c in enumerate(cells):
    for w in ("PLAN", "plan\"", "-27", "_27", "27_"):
        if w in text(i) and c["cell_type"] == "code":
            print("check cell", i, w, [l for l in text(i).splitlines() if w in l])

out = ROOT / "NLP_HW4_NTHU_115065538-28.ipynb"
with out.open("w") as f:
    json.dump(nb, f, ensure_ascii=False, indent=1)
    f.write("\n")
print("wrote", out)
