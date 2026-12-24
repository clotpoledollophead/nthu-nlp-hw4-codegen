"""E354: variant of a source that already contains E338's step with precedents (nb89_src_prec.py, nb92_src_prec.py): the same question with the 12 precedents, answered once more in thinking mode, but only for the comparisons of short descriptions that are still
close after the quick comparison and the plain completions (summed log-odds >= log(1/9), the border that step 11 uses for the exact descriptions). E334 showed that a judge that thinks longer without precedents reads the sentence more literally; here the precedents
say how such sentences are meant. One answer per order; step "precedent_q35_think"; the signal is stored as "tp" in cache/comp_*.json (kind TP in score89.py). One text for all short descriptions. Usage: var54.py SOURCE OUT. Written with Claude."""
import sys
from pathlib import Path
H = Path(__file__).resolve().parent; s = (H / sys.argv[1]).read_text(); a = "SIGNALS = {key: signals(key) for key in PAIRS}\n"
assert s.count(a) == 1 and "def precedent_prompt(" in s and "def picked(" in s
s = s.replace(a, a + '''SHOT_CLOSE = [key for key in PAIRS if key.split("|")[0] in OWN_WORDING and evidence(key) >= math.log(1 / 9)]
print(f"{len(SHOT_CLOSE)} comparisons of short descriptions get a slower look with the examples of the collection")


def slow_precedent_prompt(key, order):
    text = precedent_prompt(key, PAIRS[key], order)[0]["content"]
    assert text.count('"Correct: ') == 2
    return [{"role": "user", "content": text.replace('"Correct: ', '"Answer: ')}]


SHOT_LOOKS = run_qwen("precedent_q35_think", QWEN35, [(f"{key}|{order}|0", slow_precedent_prompt(key, order), 1)
                                                      for key in SHOT_CLOSE for order in ORDERS2], 2048)
''')
(H / sys.argv[2]).write_text(s); print(sys.argv[2], len(s), "characters")
