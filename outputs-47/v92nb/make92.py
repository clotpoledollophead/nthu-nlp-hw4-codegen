"""Version 92 = version 91 + step 8b (E306, E325, E327): for the exact descriptions with different results both reasoning models work out some calls by hand; if several answers agree on a result that no program returns, they write
general programs for it and correct them until one really returns it. Such a result is one more rival for step 9, never a vote and never an answer by itself. Takes v89nb/cache/nb89_src_mend.py (the source that was tested), adds the
weights of version 91 with v89nb/var18.py, puts the tidy form of the step (step8b.py, same prompts) into a section of its own and adapts the texts.
The step is left out for the short descriptions: there a rival needs the support of Coder-7B's plain completions, which a result that only the reasoning models find cannot have. Usage: make92.py -> nb92_src.py. Generative AI usage: written with Claude."""
import json, os, subprocess, sys; from pathlib import Path
H = Path(__file__).resolve().parent; B = H.parent / "v89nb"; subprocess.run([sys.executable, "var18.py", "cache/nb89_src_mend.py", "cache/nb92_src_w.tmp.py", "weights"], cwd=B, check=True); s = (B / "cache/nb92_src_w.tmp.py").read_text(); (B / "cache/nb92_src_w.tmp.py").unlink()
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:100]); s = s.replace(a, b)
def part(start, end):
    """The text from start up to (not including) end; both have to be unique."""
    assert s.count(start) == 1 and s.count(end) == 1, (s.count(start), s.count(end), start[:60], end[:60]); return s[s.index(start):s.index(end)]
# --- the sections 12 to 14: other results, step 8b, step 9
old = part("# %% [markdown]\n## 12. Step 9: ", "# %% [markdown]\n## 13. Step 10: ")
rules = part("RULES = [  # (name, rule, example", "\n\nHAND_CODES = {}"); found = part("HAND_CODES = {}  # programs", "def compare_text(pair, order):"); judge = part("def compare_text(pair, order):", 'ORDERS2 = ("old first", "new first")'); hand = part("BY_HAND = (", "CHOICES = run_compare("); compare = part("CHOICES = run_compare(", "# %% [markdown]\n## 13. Step 10: ")
text = lambda name, end: hand[hand.index(name + " = "):hand.index(end, hand.index(name + " = "))].rstrip("\n") + "\n"
prompts = text("BY_HAND", "\n\n\ndef ") + "\n" + text("FIT", "\n\n\ndef ") + "\n" + text("MEND", "LONGER") + text("LONGER", "\n\n\ndef ")
assert all(word in prompts for word in ("You work out by hand exactly", "Another reader worked out by hand", "Take the smallest of these calls", '"think": 10240')) and "def " not in prompts, prompts
def tidy(t, a, b):
    assert t.count(a) == 1, (t.count(a), a[:80]); return t.replace(a, b)
found = tidy(found, "HAND_CODES = {}  # programs written after the results by hand (below)\nHAND_TWICE = {}  # task id -> complete results that at least two answers by hand give (below)\n",
             "HAND_CODES = {}  # task id -> programs that return a result worked out by hand (step 8b)\nHAND_TWICE = {}  # task id -> results that at least two answers by hand give (step 8b)\n")
found = tidy(found, "def short(text, limit=300):\n", '''def shown_calls(row):
    """The calls of a task, without the comma that ends a Python tuple."""
    return [row["entry_point"] + re.sub(r",\\s*\\)$", ")", source.strip()) for source in row["inputs"]]


def short(text, limit=300):
''')
judge = tidy(judge, '''    call = [row["entry_point"] + re.sub(r",\\s*\\)$", ")", source.strip()) for source in row["inputs"]]\n''', ""); judge = tidy(judge, "short(call[i])", "short(shown_calls(row)[i])")
found = found.rstrip("\n") + '''


def all_pairs(rows):
    """The comparisons of all tasks that have an answer and at least one other result."""
    return comparable({key: pair for row in rows if FINAL[row["task_id"]][1] for key, pair in rival_pairs(row).items()})


EXACT_ROWS = [row for row in TEST if row["task_id"] not in OWN_WORDING]
SHORT_PAIRS, EXACT_PAIRS = all_pairs(OWN_ROWS), all_pairs(EXACT_ROWS)
print(f"{len(SHORT_PAIRS)} comparisons for {len({key.split('|')[0] for key in SHORT_PAIRS})} short descriptions, "
      f"{len(EXACT_PAIRS)} for {len({key.split('|')[0] for key in EXACT_PAIRS})} exact ones")

'''
step = (H / "step8b.py").read_text().rstrip("\n") + "\n\n"
intro = old[:old.index("# %%\nRULES = [")]
new = '''# %% [markdown]
## 12. The other results of a task

A vote only counts programs. Steps 8b to 12 look at the test tasks whose programs return different results. A result is a rival of step 6's answer if at least one reasoning program returns it, or at least a tenth of Coder-7B's chat programs or of one model's plain completions (at most six rivals per task).

# %%
''' + found + '''# %% [markdown]
## 13. Step 8b: results that no program returns yet

On some tasks all programs share one misreading, so the right result is not among their results and no comparison can find it. A model that works out one single call has to read the sentence again and cannot follow the pattern of a familiar program. So for the exact descriptions whose programs disagree:

1. Qwen3-8B and Qwen3.5-9B work out by hand what up to three calls return, the calls that tell the results of the programs apart (four answers each). They see only the description and the calls.
2. If at least two of the eight answers give the same result for all calls of the task and no program returns it, both models write a general program that understands the description in this way (four answers each).
3. A program that returns something else is shown to a model again, next to the values worked out by hand. The model finds the rule behind the smallest call and corrects the program (at most three rounds, two programs per round, two answers each).
4. The result becomes a rival only if an executed program returns it for every call. A program that contains the given values is not used.

Such a result is only one more rival for step 9. The answers by hand are no votes and no evidence: they are often wrong, and in our tests they did not tell right from wrong results better than the comparisons do. A result that at least two of them give becomes a rival even if fewer than a tenth of the programs return it. The short descriptions are left out, because there a rival also needs the support of Coder-7B's plain completions (step 12), which a result that no program has given cannot have.

# %%
''' + prompts + "\n\n" + step + tidy(tidy(tidy(intro, "## 12. Step 9: the answer", "## 14. Step 9: the answer"),
    "A vote only counts programs. When the results differ, the description usually says which one is meant, so a model now reads the description together with two results: the answer of step 6 and one other result. The other results are those of at least one reasoning program, or of at least a tenth of Coder-7B's chat programs or of one model's plain completions (at most six per task).",
    "When the results differ, the description usually says which one is meant, so a model now reads the description together with two results: the answer of step 6 and one other result."),
    "Tuples and sets are shown as Python writes them, because the JSON of the vote turns them into lists.", "Results are shown as Python writes them. Where one result has a tuple and the other one a list at the same place, both are shown as lists, because the scoring treats them alike.") + "# %%\n" + rules + "\n\n" + judge + 'ORDERS2 = ("old first", "new first")\n' + compare
sub(old, new)
for number, title in ((15, "Step 12: decision"), (14, "Step 11: a slower look at the close cases"), (13, "Step 10: the reverse test for the exact descriptions")): sub(f"## {number}. {title}", f"## {number + 2}. {title}")
heads = [l for l in s.split("\n") if l.startswith("## ")]; assert [l.split(".")[0] for l in heads] == [f"## {i}" for i in range(1, 18)], heads
# --- the saved answers of the new step
files = [f"{n}_out.jsonl" for n in ("hand_qwen3_think", "hand_qwen35_think", "fit_qwen3_think", "fit_qwen35_think", *(f"mend{i}_{m}_think" for m in ("q3", "q35") for i in (1, 2, 3)))]
there = [f for f in files if not (H / "reuse92").is_dir() or (H / "reuse92" / f).exists()]  # rounds that no program needed have no file
line, lines = "                    ", []
for f in there:
    if len(line) + len(f) + 4 > 124: lines.append(line.rstrip()); line = "                    "
    line += f'"{f}", '
sub('                    "plain_qwen3_out.jsonl", "choose_out.jsonl", "with_rules_out.jsonl",\n', '                    "plain_qwen3_out.jsonl",\n' + "\n".join(lines + [line.rstrip()]) + '\n                    "choose_out.jsonl", "with_rules_out.jsonl",\n')
# --- the texts (those of version 91, v91nb/make91.py, with the new step)
sub("# Code Generation (version 89: Coder-7B + Qwen3-8B + Qwen3.5-9B)", "# Code Generation (version 92: Coder-7B + Qwen3-8B + Qwen3.5-9B)")
sub("| 9 | Qwen3.5-9B | names the reading rules", "| 8b | Qwen3-8B and Qwen3.5-9B (thinking) | work out some calls by hand for the exact descriptions whose programs disagree; if several answers agree on a result that no program returns, they write and correct a general program until it returns this result; it is one more rival for step 9 | 8 answers, then 8 or more programs |\n| 9 | Qwen3.5-9B | names the reading rules")
sub("| 12 | – | adds the evidence as log-odds; the best other result", "| 12 | – | adds the evidence as log-odds, with smaller weights for the evidence that comes from the same model; the best other result")
sub("The 44 reading rules of step 9 are general conventions; the model chooses the ones that fit.",
    "The 37 reading rules of step 9 are general conventions; the model chooses the ones that fit. Every rule serves a kind of task: a rule that the model had chosen for fewer than three different test tasks was taken out.")
sub("Versions 87 (steps 1 to 6 alone: 0.9300) and 89 contain none of them.",
    "Version 87 (steps 1 to 6 alone: 0.9300), version 91 (the same as this one without step 8b: 0.9500) and this version contain none of them. Version 89 (0.9500) had equal weights in step 12 and seven more reading rules, each of which had been chosen for only one or two test tasks.")
sub("The 44 rules below were written from the solved train and dev tasks and from the usual conventions of such exercises; each one has an example from another task.",
    "The 37 rules below were written from the solved train and dev tasks, the usual conventions of such exercises and phrases that many of the descriptions share. Each one has an example with invented values; apart from everyday short lists such as [1, 2, 3], these values do not occur in the test calls. "
    "The first list had 44 rules; seven of them had been chosen for only one or two test tasks, so in effect they were written for these tasks, and they were taken out.")
sub("and the log-odds log(p / (1 - p)) are added with equal weights. p is limited to 0.02-0.98. So a sure witness counts more than an unsure one, and there are no fitted weights. So far there are three kinds:",
    "and the log-odds log(p / (1 - p)) are added. p is limited to 0.02-0.98, so a sure witness counts more than an unsure one. Here the sum only has to find the close cases, so all kinds count the same; step 12 weights them. So far there are three kinds:")
sub("the full generation takes about 9 hours on two GPUs", "the full generation takes about 10 hours on two GPUs")
assert s.count("44 r") == 1 and s.count("equal weights") == 1, (s.count("44 r"), s.count("equal weights")); OUT = H / (sys.argv[1] if len(sys.argv) > 1 else "nb92_src.py"); OUT.write_text(s); compile("\n".join(c.split("\n", 1)[1] for c in s.split("# %%") if c.strip() and not c.startswith(" [markdown]")), str(OUT), "exec"); print(len(s), "characters;", len(there), "files of the new step;", len(heads), "sections")
