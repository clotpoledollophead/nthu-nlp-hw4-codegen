"""nb87_base_src.py -> nb87_plain_src.py: the final V87. The second look is not in it (it did not pass its test), and the search prompt is removed: it was the only prompt chosen by the type of a
task, and it changes no answer of V87 (ablate87.log), so the CSV stays the same. Every replacement must match exactly once. Written with Claude."""
import re
from pathlib import Path
H = Path(__file__).resolve().parent; s = (H / "nb87_base_src.py").read_text()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
def cut(start, end):
    global s
    assert s.count(start) == 1, (s.count(start), start[:80]); i = s.index(start); s = s[:i] + s[s.index(end, i + len(start)):]
rep("Public leaderboard: **@@SCORE_EN@@** (version 80, which this version is based on: 0.9700).", "Public leaderboard: **@@SCORE_EN@@**. Versions 45 to 86 contained rules or rewritten descriptions for single test tasks (public score up to 0.9700). This version contains none of them.")
rep("All three models are used for inference only; no gradients are computed.", "Every task gets the same prompts. The test descriptions are used exactly as they are, and no prompt, rule or algorithm is written for a single task or type of task. All three models are used for inference only; no gradients are computed.")
rep("No text of ours is written for a single task.", "No text of ours is written for a single task or type of task.")
cut("| 6 | Qwen3-8B | only for tasks that ask for the minimum number of operations", "| 7 | Qwen3-8B | four independent checks"); rep("| 7 | Qwen3-8B | four independent checks", "| 6 | Qwen3-8B | four independent checks")
rep('"qwen35_out.jsonl", "search_out.jsonl", "check_out.jsonl"]', '"qwen35_out.jsonl", "check_out.jsonl"]')
cut("# %% [markdown]\n## 9. Step 6: a search prompt instead of a formula", "# %% [markdown]\n## 10. Step 7: four checks"); rep("## 10. Step 7: four checks of the winning program", "## 9. Step 6: four checks of the winning program")
rep(' and row["task_id"] not in SEARCHED]', "]"); rep('print(f"Step 7 replaced', 'print(f"Step 6 replaced'); rep('"""Steps 3 and 7: the program', '"""Steps 3 and 6: the program')
rep("The two Qwen models run in vLLM with FP8 weights.", "Qwen3-8B and Qwen3.5-9B run in vLLM with FP8 weights, Coder-7B in transformers with bf16 weights.")  # all three are Qwen models
rep("the same prompt for both Qwen models.", "the same prompt for both thinking models."); rep("The worker below serves both Qwen models.", "The worker below serves both thinking models, Qwen3-8B and Qwen3.5-9B.")
for word in ("SEARCH", "search_", "minimum_tasks", "MINIMUM", "breadth", "Step 7", "step 7", "Steps 3 and 7", "teps 1 to 7"): assert word not in s, word
if __name__ == "__main__": (H / "nb87_plain_src.py").write_text(s); compile(re.sub(r"(?m)^# %% \[markdown\]\n(?:(?!# %%).*\n?)*", "", s), "nb87", "exec"); print("written", len(s.splitlines()), "lines")
