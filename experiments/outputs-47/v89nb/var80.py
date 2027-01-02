"""(var54.py for sources in which the slower look is stored as votes, version 93 and later; for E396.) The question with the 12 precedents of the collection, answered once more by Qwen3.5-9B in thinking mode for every close comparison of the short descriptions (summed log-odds >= log(1/9)). One answer per order; step "precedent_q35_think"; answers that stop before
their last line get it from step "precedent_last_line"; the signal is stored as "tp" in cache/comp_*.json (kind TP in score89.py). One text for all short descriptions. Usage: var80.py SOURCE OUT. Written with Claude."""
import sys
from pathlib import Path
H = Path(__file__).resolve().parent; s = (H / sys.argv[1]).read_text(); a = "SIGNALS = {key: signals(key) for key in PAIRS}\n"
assert s.count(a) == 1 and "def precedent_prompt(" in s and "def ask_again_for_a_choice(" in s and "SHOT_LOOKS" not in s
s = s.replace(a, a + '''SHOT_CLOSE = [key for key in PAIRS if key.split("|")[0] in OWN_WORDING and evidence(key) >= math.log(1 / 9)]
print(f"{len(SHOT_CLOSE)} comparisons of short descriptions get a slower look with the examples of the collection")


def slow_precedent_prompt(key, order):
    text = precedent_prompt(key, PAIRS[key], order)[0]["content"]
    assert text.count('"Correct: ') == 2
    return [{"role": "user", "content": text.replace('"Correct: ', '"Answer: ')}]


SHOT_ASKED = [(f"{key}|{order}|0", slow_precedent_prompt(key, order), 1) for key in SHOT_CLOSE for order in ORDERS2]
SHOT_LOOKS = run_qwen("precedent_q35_think", QWEN35, SHOT_ASKED, 1024)
SHOT_LOOKS = ask_again_for_a_choice("precedent_last_line", SHOT_ASKED, SHOT_LOOKS)
''')
(H / sys.argv[2]).write_text(s); print(sys.argv[2], len(s), "characters")
