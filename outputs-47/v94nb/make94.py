"""Version 94 = version 92 + the parts that have passed their rules (named on the command line). Usage: make94.py PART [PART ...] -> nb94_src.py (env OUT94: another file name). Generative AI usage: written with Claude.
facts: E326, the judge of steps 9 and 11 learns how the exact descriptions were written (v89nb/var26.py, the text that was tested).
chosen: use (a') of the practice exam E350, every comparison is read only with the rules chosen for it (v89nb/var61.py); together with facts.
names: E361, step 8c, programs of Coder-7B for headers with neutral names (v89nb/var63.py). telling: E362, the judge sees calls that tell the rivals of a task apart (v89nb/var62.py).
again: E363, the closest decisions are asked once more (v89nb/var65.py; with version 92's judge text, that is without facts and chosen, v89nb/var67.py).
undecided: E365, an answer of the slower look that names no result counts as undecided (v89nb/var68.py).
lastline: E366, a slower look that stops before its last line gets "Answer:" added to its own text and its vote is read from the next word (v89nb/var69.py; instead of undecided).
The parts are always applied in the order facts, chosen, names, telling, undecided, again, lastline."""
import os, subprocess, sys; from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; ALL = {"facts": "var26.py", "chosen": "var61.py", "names": "var63.py", "telling": "var62.py", "undecided": "var68.py", "again": "var65.py", "lastline": "var69.py"}; PARTS = sys.argv[1:]; assert PARTS and set(PARTS) <= set(ALL) and not {"undecided", "lastline"} <= set(PARTS), PARTS
s = (O / "v92nb/nb92_src.py").read_text()
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
def apply(script):
    """The source after one of the tested change scripts."""
    global s; a, b = (O / f"v89nb/cache/nb94_{x}.tmp.py" for x in "ab"); a.write_text(s); subprocess.run([sys.executable, script, f"cache/{a.name}", f"cache/{b.name}"], cwd=O / "v89nb", check=True); s = b.read_text(); a.unlink(); b.unlink()
for part in ALL:
    if part in PARTS: apply("var67.py" if part == "again" and "chosen" not in PARTS else ALL[part])
sub("the full generation takes about 10 hours on two GPUs", "the full generation takes about 11 hours on two GPUs")  # 12-25: sum of the measured times, step 1 on one GPU, steps 2 to 6 on two, steps 7 to 12 on one
if "facts" in PARTS:
    sub('''The probabilities of these words are read at this place. The programs are not shown: with the programs in the prompt the judgements became much worse in our tests.
''', '''The probabilities of these words are read at this place. The programs are not shown: with the programs in the prompt the judgements became much worse in our tests.
3. **How the exact descriptions were written.** The judge's texts showed two repeated misreadings. A call whose argument is not of the kind that the sentence names first was taken for a mistake of the caller, so the phrase that covers this very case was not applied. And the names of the function and its parameters were believed more than the sentence. So for the exact descriptions the prompt also says what is known about them: every phrase stands for something that the program does, all calls are ordinary calls, and a name that disagrees with the sentence does not count. This text is the same for every exact description.
''')
if "chosen" in PARTS: sub("| 4 to 8 answers per pair |", "| 4 answers per pair |", 2)
if "names" in PARTS:
    sub('                    "choose_out.jsonl", "with_rules_out.jsonl",\n', '                    "choose_names_out.jsonl", "names_coder_out.jsonl",\n                    "choose_out.jsonl", "with_rules_out.jsonl",\n')
    sub("| 9 | Qwen3.5-9B | names the reading rules", "| 8c | Qwen3.5-9B and Qwen2.5-Coder-7B-Instruct | the first line of the function is written once more with neutral names, then Coder-7B writes programs for it (exact descriptions whose programs disagree); a result that at least a tenth of them return is one more rival for step 9 | 2 answers, then 40 programs |\n| 9 | Qwen3.5-9B | names the reading rules")
if "telling" in PARTS:
    sub("Both orders of the results are asked, with two answers each. Results are shown as Python writes them.", "Both orders of the results are asked, with two answers each. The judge sees two of the calls on which the results differ: the two shortest ones, unless another rival of the task returns the same for both; then the first two that tell the rivals apart. Without this, two rivals that differ only on a longer call would get word for word the same comparison. Results are shown as Python writes them.")
if "again" in PARTS:
    sub('                    "without_rules_out.jsonl", "reverse_out.jsonl", "think_out.jsonl", "wording_out.json"]\n', '                    "without_rules_out.jsonl", "reverse_out.jsonl", "think_out.jsonl",\n                    "again_out.jsonl", "again_think_out.jsonl", "wording_out.json"]\n')
    sub("the best other result replaces the answer if the odds are at least 3 : 1, and for a short description every kind of evidence has to agree | final answer |", "for the closest decisions Qwen3.5-9B answers the questions of steps 9 and 11 once more; the best other result replaces the answer if the odds are at least 3 : 1, and for a short description every kind of evidence has to agree | final answer |")
if "lastline" in PARTS:
    if "again" in PARTS: sub('"again_think_out.jsonl", "wording_out.json"]', '"again_think_out.jsonl", "last_line_out.jsonl",\n                    "again_last_line_out.jsonl", "wording_out.json"]')
    else: sub('"think_out.jsonl", "wording_out.json"]', '"think_out.jsonl", "last_line_out.jsonl",\n                    "wording_out.json"]')
sub("# Code Generation (version 92: Coder-7B + Qwen3-8B + Qwen3.5-9B)", "# Code Generation (version 94: Coder-7B + Qwen3-8B + Qwen3.5-9B)")
NEW = [text for part, text in (("facts", "what the judge is told about the exact descriptions"), ("names", "step 8c"), ("telling", "the choice of the calls that the judge sees"), ("undecided", "the rule for answers without a choice"), ("lastline", "the completed last lines of the slower look"), ("again", "the second look at the closest decisions")) if part in PARTS]
sub("version 91 (the same as this one without step 8b: 0.9500) and this version contain none of them.", f"version 91 (steps 1 to 12 without step 8b: 0.9500), version 92 (this one without {' and '.join([', '.join(NEW[:-1]), NEW[-1]] if len(NEW) > 1 else NEW)}: 0.9500) and this version contain none of them.")
OUT = H / os.environ.get("OUT94", "nb94_src.py"); OUT.write_text(s); compile("\n".join(c.split("\n", 1)[1] for c in s.split("# %%") if c.strip() and not c.startswith(" [markdown]")), str(OUT), "exec"); print(len(s), "characters, parts:", [p for p in ALL if p in PARTS])
