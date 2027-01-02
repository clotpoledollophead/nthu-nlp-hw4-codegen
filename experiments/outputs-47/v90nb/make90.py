"""Version 90 = version 89 with only general reading rules: source of the notebook. Takes v89nb/cache/nb89_src_gen.py (var91.py: rule examples that share values with a test call get other ones, apart from everyday short lists; var16.py: rules that were chosen for fewer than three
test tasks taken out) and adapts the texts. Usage: make90.py [SRC] -> nb90_src.py. Generative AI usage: written with Claude."""
import sys; from pathlib import Path
H = Path(__file__).resolve().parent; s = Path(sys.argv[1] if len(sys.argv) > 1 else H.parent / "v89nb/cache/nb89_src_gen.py").read_text()
def sub(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
sub("# Code Generation (version 89: Coder-7B + Qwen3-8B + Qwen3.5-9B)", "# Code Generation (version 90: Coder-7B + Qwen3-8B + Qwen3.5-9B)")
sub("The 44 reading rules of step 9 are general conventions; the model chooses the ones that fit.",
    "The 37 reading rules of step 9 are general conventions; the model chooses the ones that fit. Every rule serves a kind of task: a rule that the model had chosen for fewer than three different test tasks was taken out.")
sub("Versions 87 (steps 1 to 6 alone: 0.9300) and 89 contain none of them.",
    "Version 87 (steps 1 to 6 alone: 0.9300) and this version contain none of them. Version 89 (0.9500) was the same pipeline with seven more reading rules, each of which had been chosen for only one or two test tasks.")
sub("The 44 rules below were written from the solved train and dev tasks and from the usual conventions of such exercises; each one has an example from another task.",
    "The 37 rules below were written from the solved train and dev tasks, the usual conventions of such exercises and phrases that many of the descriptions share. Each one has an example with invented values; apart from everyday short lists such as [1, 2, 3], these values do not occur in the test calls. "
    "The first list had 44 rules; seven of them had been chosen for only one or two test tasks, so in effect they were written for these tasks, and they were taken out.")
assert s.count("44 r") == 1; (H / "nb90_src.py").write_text(s); print(len(s), "characters")
