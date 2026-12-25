"""Version 97 = version 95 with the parts that have passed their rules after it: "steps" = E383, second variant (../v89nb/var75.py with "steps one"): Qwen3.5-9B says which exact descriptions tell of steps made one after another, and their comparisons ask for the steps written down as a proof;
"round2" = E387 (../v89nb/var76.py): a new answer is compared with the remaining results once more. Here the version number, the text cells and the list of saved answers follow.
Usage: make97.py PART [PART ...] -> nb97_src.py. Generative AI usage: written with Claude."""
import subprocess, sys; from pathlib import Path
H = Path(__file__).resolve().parent; V = H.parent / "v89nb"; PARTS = sys.argv[1:] or ["steps"]; OUT = H / "nb97_src.py"; assert "steps" in PARTS and set(PARTS) <= {"steps", "round2"}
subprocess.run([sys.executable, str(V / "var75.py"), "../v95nb/nb95_src.py", "../v97nb/nb97_src.py", "steps", "one"], check=True)
if "round2" in PARTS: subprocess.run([sys.executable, str(V / "var76.py"), "../v97nb/nb97_src.py", "../v97nb/nb97_src.py"], check=True)
s = OUT.read_text()
def sub(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
sub("# Code Generation (version 95: ", "# Code Generation (version 97: ")
sub("names the reading rules that fit the difference between two results, then compares the answer of step 6 with every other result | 4 answers per pair |",
    "names the reading rules that fit the difference between two results, then compares the answer of step 6 with every other result; for exact descriptions that tell of steps made one after another (it decides which ones do) it writes the steps down as a proof | 4 answers per pair |")
sub("This text is the same for every exact description.\n", "This text is the same for every exact description.\n"
    "4. **Proof by steps.** Some exact descriptions tell of steps that are made one after another (swaps, moves, items taken from the ends) and ask whether something can be reached, or for the fewest steps. Such a result is hard to judge by reading: in two test tasks the judge had accepted \"not possible\" although a few steps reach the goal. "
    "But it is easy to check once the steps are written down. So Qwen3.5-9B first says for every exact description whether it is of this kind (two answers, one \"yes\" is enough). For these descriptions the comparison then asks for the steps that reach each result, one per line, each one checked against the sentence. Steps that work are a proof. The slower look of step 11 gets the same text.\n")
sub('                    "choose_out.jsonl", "with_rules_out.jsonl",\n', '                    "choose_out.jsonl", "choose_steps_out.jsonl", "with_rules_out.jsonl", "by_steps_out.jsonl",\n')
if "round2" in PARTS:
    sub("and for a short description every kind of evidence has to agree | final answer |", "and for a short description every kind of evidence has to agree; a new answer is then compared with the remaining results in the same way | final answer |")
    sub('                    "wording_out.json"]', '                    "round2_choose_out.jsonl", "round2_with_rules_out.jsonl", "round2_without_rules_out.jsonl",\n                    "round2_by_steps_out.jsonl", "round2_think_out.jsonl", "round2_last_line_out.jsonl",\n                    "wording_out.json"]')
    sub("For a short description the rival also needs the support of every kind of evidence, the slower look included.", "For a short description the rival also needs the support of every kind of evidence, the slower look included.\n\n"
        "**Once more for the new answers.** In step 9 every rival meets only the answer of step 6. So a new answer has never been compared with the other results of its task. The same comparison (steps 9 to 12, same prompts, weights and threshold) is therefore repeated once for every replaced answer, with the new answer in the place of the old one.")
OUT.write_text(s); print("version 97:", len(s), "characters; parts:", *PARTS)
