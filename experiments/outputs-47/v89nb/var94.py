"""E434: how the collection itself uses a word. The descriptions share their words ("camel case", "nested list", "consecutive duplicates"), and the calls and sentences of other exercises show what the authors mean by them. For every comparison in which Coder-7B's
completions prefer the other result, Qwen3.5-9B sees the closest exercises of the collection (train, dev and test: the sentence and the first call; the expected result only for train and dev) and says whether they settle which result is meant.
The closest exercises are found by the words that they share, rare words count more. One text and one rule for all tasks, no task named; a task is never its own example. Changes no answer by itself: the signal is stored as "shots" in cache/comp_*.json and scored by e434/eval434.py.
Usage: var94.py SOURCE OUT (SOURCE = version 101). Written with Claude."""
import sys
from pathlib import Path
s = Path(sys.argv[1]).read_text()
a = '''for key in CLOSE:
    SIGNALS[key].append(picked(LOOKS, key, len(rule_sets(key))))
'''
assert s.count(a) == 1, s.count(a)
s = s.replace(a, a + '''
COLLECTION = {row["task_id"]: row for name in ("train", "dev", "test") for row in read_jsonl(DATA_DIR / f"{name}.jsonl")}


def stems(row):
    """The words of a description and of its function name, without the endings of the plural."""
    text = re.sub(r"([a-z])([A-Z])", r"\\\\1 \\\\2", f"{description(row)} {row['entry_point']}").replace("_", " ").lower()
    return {re.sub(r"(?<=\\\\w\\\\w)ies$", "y", word) if word.endswith("ies") else re.sub(r"(?<=\\\\w\\\\w[^s])s$", "", word)
            for word in re.findall(r"[a-z]+|\\\\d+", text)}


STEMS = {tid: stems(row) for tid, row in COLLECTION.items()}
SEEN_IN = Counter(word for found in STEMS.values() for word in found)
WEIGHT = {word: math.log(len(STEMS) / count) ** 2 for word, count in SEEN_IN.items()}


def closest(row, count=6, least=0.3):
    """The exercises that share the most words with a description (cosine, rare words count more), the closest one last."""
    mine = stems(row)
    size = lambda found: math.sqrt(sum(WEIGHT.get(word, 0) for word in found))
    near = {tid: sum(WEIGHT[word] for word in mine & found) / (size(mine) * size(found))
            for tid, found in STEMS.items() if tid != row["task_id"]}
    return [tid for tid in sorted(near, key=lambda tid: (-near[tid], tid))[:count] if near[tid] >= least][::-1]


def exercise_line(row):
    if "test_list" in row:  # train and dev: the first test with its result
        return f"- {description(row)} First test: {short(re.sub(r'^assert +', '', row['test_list'][0].strip()))}"
    return f"- {description(row)} First call: {short(shown_calls(row)[0])}"


USAGE = """The sentence comes from a collection of small Python exercises, and its authors use the same words in other exercises, too. These are the exercises of the collection that are closest to the sentence, each with its first call (if the result of this call is known, it is shown as well):

{lines}

They show what the authors mean by a word, and what the values look like that they call by this word. Find out whether this settles which of the two results above is meant. Both are real results of programs, so do not work them out again.
1. Say in one line at which point the two results differ, and quote the word or phrase of the sentence that is about this point.
2. Quote every exercise above that uses the same word or phrase, or that has values of the kind it stands for, and say what it shows about this point. Most exercises will show nothing about it.
3. Compare the two results with what the exercises show. What the authors show counts more than the usual meaning of a word.

End with one line: "Correct: A" or "Correct: B" if the exercises show which result is meant, or "Correct: both" if they do not settle this point."""


def usage_prompt(key, order):
    pair = PAIRS[key]
    lines = "\\\\n".join(exercise_line(COLLECTION[tid]) for tid in closest(pair["row"]))
    most = 4 if pair["row"]["task_id"] in OWN_WORDING else 2
    return [{"role": "user", "content": compare_head(pair, order, CHOSEN[key], most) + "\\\\n\\\\n" + USAGE.format(lines=lines)}]


USED = [key for key in PAIRS if SIGNALS[key][1] > 0 and closest(PAIRS[key]["row"])]
print(f"{len(USED)} comparisons are checked against the closest exercises of the collection")
WITH_SHOTS = run_compare("with_usage", "verdicts", {f"{key}|{order}": usage_prompt(key, order) for key in USED for order in ORDERS2})
'''.replace("\\\\", "\\"))
Path(sys.argv[2]).write_text(s); print(sys.argv[2], len(s), "characters")
