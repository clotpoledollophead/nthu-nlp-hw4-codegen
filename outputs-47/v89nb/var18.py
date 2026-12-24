"""Version 91: variant of the notebook source with the new kinds of evidence in the decision (step 12), if they have passed their rules. hand: the results worked out by hand (E303; the source must come from var03.py) are one more term of
the sum; for a short description a rival still needs the support of the comparison, the plain completions and the slower look (rule U). names: the comparison of an exact description is averaged with the same comparison with neutral names
(E315, JN). weights: the kinds of evidence that all come from Qwen3.5-9B
count 0.54 each instead of 1, because their errors depend on each other (E318). The slower look is asked for the same close cases as before, so the new terms do not change which prompts are sent. Usage: var18.py SOURCE OUT hand|names|weights [...] (after var17.py). Generative AI usage: written with Claude."""
import sys; from pathlib import Path
H = Path(__file__).resolve().parent; SRC, OUT, PARTS = H / sys.argv[1], H / sys.argv[2], sys.argv[3:]; s = SRC.read_text(); assert PARTS and set(PARTS) <= {"hand", "names", "weights"}
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
if "names" in PARTS:
    v = (H / "var15.py").read_text(); body = v[v.index("s = s.replace(a, a + '''") + len("s = s.replace(a, a + "):]; body = eval(body[:body.index("''')") + 3])  # the block of E315, word for word
    block = body[body.index("HIDDEN_PAIRS = {"):] if "NEUTRAL = {" in s else body
    a = '''WITHOUT = run_compare("without_rules", "verdicts", {f"{key}|{order}": compare_prompt(pair, order, [])
                                                    for key, pair in PAIRS.items() for order in ORDERS2
                                                    if not CHOSEN[key] or key.split("|")[0] not in OWN_WORDING})
'''
    sub(a, a + block)
    a = '''for key in CLOSE:
    SIGNALS[key].append(picked(LOOKS, key, len(rule_sets(key))))
'''
    sub(a, a + '''for key in HIDDEN_PAIRS:  # exact descriptions: the comparison with the function's names and the one with neutral names count half each
    judged = [verdict(records, key) for records in (HIDDEN_WITH, HIDDEN_WITHOUT) if f"{key}|{ORDERS2[0]}" in records]
    SIGNALS[key][0] = (SIGNALS[key][0] + sum(judged) / len(judged)) / 2
''')
    new = ["hidden_with_out.jsonl", "hidden_without_out.jsonl"] + ["choose_names_out.jsonl"] * ('"choose_names_out.jsonl"' not in s)
    sub('"think_out.jsonl", "wording_out.json"', '"think_out.jsonl", "wording_out.json", ' + ", ".join(f'"{n}"' for n in new))
if "hand" in PARTS:
    assert "def hand_signal(key):" in s, "run var03.py first"
    sub("EVIDENCE = {key: evidence(key) for key in PAIRS if possible(key)}", "EVIDENCE = {key: evidence(key) + log_odds(hand_signal(key)) for key in PAIRS if possible(key)}")
    sub('"think_out.jsonl", "wording_out.json"', '"think_out.jsonl", "wording_out.json", ' + ", ".join(f'"{n}_out.jsonl"' for n in ("hand_qwen3_think", "hand_qwen35_think", "fit_qwen3_think", "fit_qwen35_think")))
if "weights" in PARTS:
    sub("The slower look of step 11 is the fourth kind of evidence. ", "The slower look of step 11 is the fourth kind of evidence. Three of the four kinds come from Qwen3.5-9B, so their errors are not independent: on the labelled comparisons of version 89 their log-odds are correlated by 0.42 on average within a class (the comparison and the slower look by 0.8), while the comparison and Coder-7B's plain completions are not (-0.2). A plain sum would count the same opinion more than once. So each of the three gets the weight 1 / (1 + 2 x 0.42) = 0.54, and the sum is scaled back to its old total weight. ")
if "weights" in PARTS:  # after hand: the sum of step 12, not the one that chooses the close cases
    a = "EVIDENCE = {key: evidence(key)" + (" + log_odds(hand_signal(key))" if "hand" in PARTS else "") + " for key in PAIRS if possible(key)}"
    sub(a, '''SAME_MODEL = 0.54  # weight of each kind of evidence that comes from Qwen3.5-9B: 1 / (1 + 2 * 0.42), see above


def decision(key):
    """The sum of the log-odds with the weights, scaled to the total weight of the plain sum."""
    compared, plain, *others = SIGNALS[key]
    kinds = 3 if key.split("|")[0] in OWN_WORDING else 4
    total = log_odds(plain) + SAME_MODEL * sum(log_odds(signal) for signal in [compared, *others])
    return total * kinds / (1 + SAME_MODEL * (kinds - 1))


''' + a.replace("evidence(key)", "decision(key)"))
OUT.write_text(s); print(len(s), "characters; evidence:", " ".join(PARTS))
