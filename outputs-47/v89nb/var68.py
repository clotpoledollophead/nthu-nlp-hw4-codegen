"""E365: in the slower look an answer that names no result (the reasoning ran into its limit) counts as undecided instead of being left out. Before, one single vote out of four was read as full certainty (labelled task 596: one vote for a wrong result, three answers without a conclusion). Apply before
var65.py / var67.py. Usage: var68.py SOURCE OUT. Generative AI usage: written with Claude."""
import sys; from pathlib import Path
H = Path(__file__).resolve().parent; s = (H / sys.argv[1]).read_text()
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
sub('''    """Mean over the answers that name a result: 1 for the second result of the pair, -1 for the first one."""
''', '''    """Mean over the answers: 1 for the second result of the pair, -1 for the first one, 0 if an answer names none."""
''')
sub('''                if letters:
                    votes.append(1 if (letters[-1].upper() == "B") == (order == "old first") else -1)
    return sum(votes) / len(votes) if votes else 0.0
''', '''                votes.append(0 if not letters else 1 if (letters[-1].upper() == "B") == (order == "old first") else -1)
    return sum(votes) / len(votes)
''')
sub("Both orders are asked twice, the exact descriptions again with and without the chosen rules." if "Both orders are asked twice, the exact descriptions again with and without the chosen rules." in s else "Both orders are asked twice.",
    ("Both orders are asked twice, the exact descriptions again with and without the chosen rules." if "Both orders are asked twice, the exact descriptions again with and without the chosen rules." in s else "Both orders are asked twice.") + " An answer whose reasoning ends without a choice counts as undecided.")
(H / sys.argv[2]).write_text(s); print(len(s), "characters"); compile("\n".join(c.split("\n", 1)[1] for c in s.split("# %%") if c.strip() and not c.startswith(" [markdown]")), "var68", "exec")
