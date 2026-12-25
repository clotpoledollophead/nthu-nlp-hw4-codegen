"""E387, a version of the notebook source: every rival is compared only with the answer of step 6, so a replaced answer has never been compared with the other rivals. Here a new answer is compared with all remaining results once more:
the same questions (rules, comparison or proof by steps, plain completions, reverse test, slower look for the close cases), the same weights and the same threshold; at most one more round. The same for every task with a replaced answer.
The code of steps 9 to 12 is put into functions that are called for both rounds; the prompts of the first round stay word for word the same. Usage: var76.py SOURCE OUT   (SOURCE already contains var75.py's part "steps"). Generative AI usage: written with Claude."""
import sys
from pathlib import Path
H = Path(__file__).resolve().parent; s = (H / sys.argv[1]).read_text(); HOW = "any" if "if any(says_yes(text)" in s else "all"
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
sub('''    return {"row": row, "outputs": second[0], "key": answer_key(second[0]), "old": old, "new": new,
            "codes": {"old": first[1], "new": second[1]}}''', '''    return {"row": row, "outputs": second[0], "present": answer_key(first[0]), "key": answer_key(second[0]), "old": old, "new": new,
            "codes": {"old": first[1], "new": second[1]}}''')
# --- step 9
a = s.index('ORDERS2 = ("old first", "new first")\n'); b = s.index('# %%', a)
s = s[:a] + '''ORDERS2 = ("old first", "new first")
TOGETHER = {}  # task id -> its comparisons
CHOSEN, WITH_RULES, WITHOUT, WITH_STEPS = {}, {}, {}, set()


def judge(pairs, run=""):
    """Step 9 for these comparisons. The names of the answer files begin with run."""
    TOGETHER.update({key.split("|")[0]: [] for key in pairs})
    for key, pair in pairs.items():
        TOGETHER[key.split("|")[0]].append(pair)
    choices = run_compare(run + "choose", "answers", {f"{key}|{order}": choose_prompt(pair, order)
                                                      for key, pair in pairs.items() for order in ORDERS2})
    CHOSEN.update({key: chosen_rules(choices, key) for key in pairs})
    if not run:
        said = run_compare("choose_steps", "answers", {
            tid: [{"role": "user", "content": some[0]["row"]["prompt"].rstrip() + "\\n\\n" + STEPS_ASK}]
            for tid, some in TOGETHER.items() if tid not in OWN_WORDING})
        WITH_STEPS.update(tid for tid, record in said.items() if @@HOW@@(says_yes(text) for text in record["texts"]))
        print(f"{len(WITH_STEPS)} of {len(said)} exact descriptions tell of steps: {' '.join(sorted(WITH_STEPS))}")
    prompts = {"with_rules": {}, "without_rules": {}, "by_steps": {}}
    for key, pair in pairs.items():
        steps = key.split("|")[0] in WITH_STEPS
        name, make = ("by_steps", steps_prompt) if steps else ("with_rules" if CHOSEN[key] else "without_rules", compare_prompt)
        prompts[name].update({f"{key}|{order}": make(pair, order, CHOSEN[key]) for order in ORDERS2})
    for name, asked in prompts.items():
        for i, record in run_compare(run + name, "long verdicts" if name == "by_steps" else "verdicts", asked).items():
            if i in asked:
                (WITH_RULES if CHOSEN[i.rsplit("|", 1)[0]] else WITHOUT)[i] = record


judge(PAIRS)

'''.replace("@@HOW@@", HOW) + s[b:]
# --- step 10
sub('''# The difference is divided by 4, because the words of a sentence are no independent witnesses.
REVERSE = {key: math.tanh((mean_likelihood(key) - mean_likelihood(key.split("|")[0] + "|answer")) / 8) for key in PAIRS
           if key in LIKELIHOOD and key.split("|")[0] + "|answer" in LIKELIHOOD}''', '''def reverse_signal(new, old):
    """The difference is divided by 4, because the words of a sentence are no independent witnesses."""
    return math.tanh((mean_likelihood(new) - mean_likelihood(old)) / 8)


REVERSE = {key: reverse_signal(key, key.split("|")[0] + "|answer") for key in PAIRS
           if key in LIKELIHOOD and key.split("|")[0] + "|answer" in LIKELIHOOD}''')
# --- step 11
sub('''    tid, pair = key.split("|")[0], PAIRS[key]
    judged =''', '''    tid, pair = key.split("|")[0], ALL_PAIRS[key]
    judged =''')
sub('''found.get(pair["key"], 0) - found.get(answer_key(FINAL[tid][1]), 0) for found in forms]''', '''found.get(pair["key"], 0) - found.get(pair["present"], 0) for found in forms]''')
a = s.index('SIGNALS = {key: signals(key) for key in PAIRS}\n'); b = s.index('# %%', a)
s = s[:a] + '''def look_closely(pairs, run=""):
    """All evidence for these comparisons, with the slower look where it is close. Returns the close ones and their votes."""
    ALL_PAIRS.update(pairs)
    SIGNALS.update({key: signals(key) for key in pairs})
    close = [key for key in pairs if possible(key) and evidence(key) >= math.log(1 / 9)]
    print(f"{len(close)} of {len(pairs)} comparisons are close")
    asked = [(f"{key}|{order}|{number}", pick_prompt(pairs[key], order, rules), 2)
             for key in close for order in ORDERS2 for number, rules in enumerate(rule_sets(key))]
    votes = ask_again_for_a_choice(run + "last_line", asked, run_qwen(run + "think", QWEN35, asked, 1024))
    for key in close:
        SIGNALS[key].append(picked(votes, key, len(rule_sets(key))))
    return close, votes


SIGNALS, ALL_PAIRS = {}, {}
CLOSE, LOOKS = look_closely(PAIRS)

''' + s[b:]
# --- step 12
a = s.index('EVIDENCE = {key: decision(key) for key in PAIRS if possible(key)}\n'); b = s.index('write_submission(SUBMISSION_PATH, ANSWERS)\n', a)
s = s[:a] + '''def winners(evidence):
    """{task id: the rival with the highest sum} where the odds are at least 3 : 1."""
    best = {tid: max((key for key in evidence if key.split("|")[0] == tid), key=evidence.get)
            for tid in dict.fromkeys(key.split("|")[0] for key in evidence)}
    return {tid: key for tid, key in best.items() if evidence[key] >= math.log(3)}


EVIDENCE = {key: decision(key) for key in PAIRS if possible(key)}
FIRST = winners(EVIDENCE)
ANSWERS = {row["task_id"]: FINAL[row["task_id"]][1] for row in TEST} | {tid: PAIRS[key]["outputs"] for tid, key in FIRST.items()}
changed = list(FIRST)
print(f"Step 12 replaced {len(changed)} answers: {' '.join(changed)}")

# Once more: a new answer has only been compared with the old one, so now it is compared with the other results of the task.
result = lambda pair: (pair["outputs"], pair["codes"]["new"])
SECOND_PAIRS = comparable({f"{key}>{FIRST[tid].split('|')[1]}": make_pair(pair["row"], result(PAIRS[FIRST[tid]]), result(pair))
                           for key, pair in PAIRS.items() for tid in [key.split("|")[0]] if tid in FIRST and key != FIRST[tid]})
judge(SECOND_PAIRS, "round2_")
REVERSE.update({key: reverse_signal(key.split(">")[0], FIRST[key.split("|")[0]]) for key in SECOND_PAIRS
                if key.split(">")[0] in LIKELIHOOD and FIRST[key.split("|")[0]] in LIKELIHOOD})
SECOND_CLOSE, SECOND_LOOKS = look_closely(SECOND_PAIRS, "round2_")
SECOND = winners({key: decision(key) for key in SECOND_PAIRS if possible(key)})
ANSWERS.update({tid: SECOND_PAIRS[key]["outputs"] for tid, key in SECOND.items()})
print(f"The second round changed {len(SECOND)} of these answers: {' '.join(SECOND)}")
''' + s[b:]
(H / sys.argv[2]).write_text(s); print(len(s), "characters")
