"""Version 91 = version 90 (only general reading rules) with smaller weights for the kinds of evidence that come from the same model (E318): source of the notebook. Takes v89nb/cache/nb89_src_gen.py, adds the weights with
v89nb/var18.py and adapts the texts. Usage: make91.py -> nb91_src.py. Generative AI usage: written with Claude."""
import subprocess, sys; from pathlib import Path
H = Path(__file__).resolve().parent; B = H.parent / "v89nb"; subprocess.run([sys.executable, "var18.py", "cache/nb89_src_gen.py", "cache/nb91_src_w.py", "weights"], cwd=B, check=True); s = (B / "cache/nb91_src_w.py").read_text()
def sub(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
sub("# Code Generation (version 89: Coder-7B + Qwen3-8B + Qwen3.5-9B)", "# Code Generation (version 91: Coder-7B + Qwen3-8B + Qwen3.5-9B)")
sub("| 12 | – | adds the evidence as log-odds; the best other result", "| 12 | – | adds the evidence as log-odds, with smaller weights for the evidence that comes from the same model; the best other result")
sub("The 44 reading rules of step 9 are general conventions; the model chooses the ones that fit.",
    "The 37 reading rules of step 9 are general conventions; the model chooses the ones that fit. Every rule serves a kind of task: a rule that the model had chosen for fewer than three different test tasks was taken out.")
sub("Versions 87 (steps 1 to 6 alone: 0.9300) and 89 contain none of them.",
    "Version 87 (steps 1 to 6 alone: 0.9300) and this version contain none of them. Version 89 (0.9500) was the same pipeline with equal weights in step 12 and with seven more reading rules, each of which had been chosen for only one or two test tasks.")
sub("The 44 rules below were written from the solved train and dev tasks and from the usual conventions of such exercises; each one has an example from another task.",
    "The 37 rules below were written from the solved train and dev tasks, the usual conventions of such exercises and phrases that many of the descriptions share. Each one has an example with invented values; apart from everyday short lists such as [1, 2, 3], these values do not occur in the test calls. "
    "The first list had 44 rules; seven of them had been chosen for only one or two test tasks, so in effect they were written for these tasks, and they were taken out.")
sub("and the log-odds log(p / (1 - p)) are added with equal weights. p is limited to 0.02-0.98. So a sure witness counts more than an unsure one, and there are no fitted weights. So far there are three kinds:",
    "and the log-odds log(p / (1 - p)) are added. p is limited to 0.02-0.98, so a sure witness counts more than an unsure one. Here the sum only has to find the close cases, so all kinds count the same; step 12 weights them. So far there are three kinds:")
assert s.count("44 r") == 1 and s.count("equal weights") == 1, (s.count("44 r"), s.count("equal weights")); (H / "nb91_src.py").write_text(s); print(len(s), "characters")
