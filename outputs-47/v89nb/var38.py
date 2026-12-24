"""E338: variant of the notebook source for the short descriptions: Qwen3.5-9B compares the two results once more, now with precedents of the collection itself. The test has 344 exact descriptions, which say what the author's function really returns; for 240 of
them E308 has a short sentence written by Qwen3.5-9B. The 12 pairs (short sentence -> exact description) that are most similar to the new sentence show how such sentences are meant here (what comes back if nothing is found, the order, the form of the result).
E299 (solved train/dev tasks as precedents) failed because the 132 solved tasks have too few similar ones. A task is never its own precedent; the same text for every task; the chosen reading rules stay in the prompt. Step "with_precedents"; the signal is stored
as "shots" in cache/comp_*.json. Usage: var38.py SOURCE OUT. Written with Claude."""
import sys
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; s = (H / sys.argv[1]).read_text()
a = '''WITHOUT = run_compare("without_rules", "verdicts", {f"{key}|{order}": compare_prompt(pair, order, [])
                                                    for key, pair in PAIRS.items() for order in ORDERS2
                                                    if not CHOSEN[key] or key.split("|")[0] not in OWN_WORDING})
'''
assert s.count(a) == 1
s = s.replace(a, a + f'''
SHORT_FORMS = json.loads(Path({str(O / "e308/short308.json")!r}).read_text())  # task id -> short sentence
KEPT_FORMS = json.loads(Path({str(O / "e308/kept308.json")!r}).read_text())
EXACT_FORMS = {{row["task_id"]: row for row in read_jsonl(DATA_DIR / "test.jsonl") if row["task_id"] in set(KEPT_FORMS)}}
''' + '''
PRECEDENTS = """The sentence comes from a collection of small Python exercises. Each sentence is a short summary of a finished function, so it can leave open what this function really does. For some other tasks of the collection there is also an exact description of what the author's function returns. The most similar ones, first the short sentence, then the exact description:

{lines}

One of the two results above is what the author's own function returns for the new task. Both results are real, so do not work out the values again. Find out which one it is:
1. Say in one line at which point the two results differ.
2. How did the authors settle this kind of point in the examples above{rules}? Name the examples that really speak about it; most of them will not.
3. Which result fits the sentence and these habits better? If no example speaks about the point, take the usual reading of the sentence.

End with one line: "Correct: A" or "Correct: B"."""


def sentence_words(row, sentence):
    return words(sentence + " def " + row["prompt"].split("def ")[-1].split("\\n")[0])


def precedents(row, count=12):
    """The most similar tasks with a short and an exact sentence, the most similar one last."""
    target = sentence_words(row, description(row))
    near = lambda tid: len(target & FORM_WORDS[tid]) / max(len(target | FORM_WORDS[tid]), 1)
    return sorted((tid for tid in FORM_WORDS if tid != row["task_id"]), key=lambda tid: (-near(tid), int(tid[5:])))[:count][::-1]


FORM_WORDS = {tid: sentence_words(row, SHORT_FORMS[tid]) for tid, row in EXACT_FORMS.items()}


def precedent_prompt(key, pair, order):
    lines = "\\n".join(f"- {SHORT_FORMS[tid]} -> {description(EXACT_FORMS[tid])}" for tid in precedents(pair["row"]))
    text = PRECEDENTS.replace("{lines}", lines).replace("{rules}", " and in the rules" if CHOSEN[key] else "")
    return [{"role": "user", "content": compare_head(pair, order, CHOSEN[key]) + "\\n\\n" + text}]


WITH_SHOTS = run_compare("with_precedents", "verdicts", {f"{key}|{order}": precedent_prompt(key, pair, order)
                                                         for key, pair in PAIRS.items() if key.split("|")[0] in OWN_WORDING for order in ORDERS2})
''')
(H / sys.argv[2]).write_text(s); print(len(s), "characters")
