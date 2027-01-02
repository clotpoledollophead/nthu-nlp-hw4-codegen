"""E427: many slower looks for the short descriptions whose decision is not clear. Step 11 asks four times and only where the comparison and the completions both speak for the rival. Here every comparison of a short description in which at least one of the
two speaks for the rival, and whose sum is at least 1 : 9, gets the same question 16 times (8 per order). The decision of step 12 does not change; the means are written to many.json. Usage: var92.py SOURCE OUT (SOURCE = version 101). Written with Claude."""
import sys
from pathlib import Path
s = Path(sys.argv[1]).read_text()
def swap(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
swap('''for key in CLOSE:
    SIGNALS[key].append(picked(LOOKS, key, len(rule_sets(key))))
''', '''WIDE = [key for key in PAIRS if key.split("|")[0] in OWN_WORDING and max(SIGNALS[key][:2]) > 0
        and sum(log_odds(signal) for signal in SIGNALS[key][:2]) >= math.log(1 / 9)]
MANY = [(f"{key}|{order}|{number}", pick_prompt(PAIRS[key], order, rules), 8)
        for key in WIDE for order in ORDERS2 for number, rules in enumerate(rule_sets(key))]
MANY_LOOKS = ask_again_for_a_choice("many_last_line", MANY, run_qwen("many_think", QWEN35, MANY, 1024))
(OUTPUT_DIR / "many.json").write_text(json.dumps({key: {
    "votes": [vote * (1 if order == "old first" else -1) for order in ORDERS2 for n in range(len(rule_sets(key)))
              for vote in MANY_LOOKS[f"{key}|{order}|{n}"]], "J": SIGNALS[key][0], "P": SIGNALS[key][1]} for key in WIDE}))
print(f"{len(WIDE)} comparisons with many slower looks")
for key in CLOSE:
    SIGNALS[key].append(picked(LOOKS, key, len(rule_sets(key))))
''')
Path(sys.argv[2]).write_text(s); print(sys.argv[2], len(s), "characters")
