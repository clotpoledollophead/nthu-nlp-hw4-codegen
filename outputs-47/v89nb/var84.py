"""E396 for a notebook: the slower look (step 11) also settles short descriptions on which the comparison and the plain programs disagree, and it is asked a second time with twelve examples of the collection in both wordings. The examples are made by the three models: Qwen3-8B writes the exact sentence of every solved task, Qwen3.5-9B turns the exact test descriptions back into short ones.
Used after var83.py (up to four calls in the comparison of short descriptions). Usage: var84.py SOURCE OUT RULE [lab]   RULE = kinds of slower looks and limit, for example "T TP 6"; lab = source for the labelled lists of collect89.py, where the examples come from the saved files, because there TEST is another list. Written with Claude."""
import sys
from pathlib import Path
SRC, OUT, RULE = sys.argv[1:4]; LAB = "lab" in sys.argv[4:]; *KINDS, LIMIT = RULE.split(); assert set(KINDS) <= {"T", "TP"} and KINDS; H = Path(__file__).resolve().parent; s = (H / SRC if not Path(SRC).is_absolute() else Path(SRC)).read_text()
def swap(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:100]); s = s.replace(a, b)
STEP = '''# %% [markdown]
## 15b. Examples of both wordings

What the author of a short description had in mind is often not in the sentence, but other tasks of the collection show the author's habits. The exact descriptions of the competition are such examples: they say what the author's function really returns, only their short form is missing. Two models write it:

1. Qwen3-8B sees every solved task with its program and its tests and writes the exact sentence for it. So every solved task exists in both wordings.
2. With the eight most similar of these pairs as examples, Qwen3.5-9B turns every exact test description back into the short sentence that it may have been. A sentence that still has at least 85 % of the exact one's content words is not short and is left out.

The test descriptions themselves stay as they are: the short forms are only used as examples in the slower look at *other* tasks (step 11), never for the task they belong to.

# %%
MAKE_EXACT = """Below is a Python programming task: its description, the reference solution, and the tests the reference passes.

Description: {description}

Reference solution:
```python
{code}
```

Tests:
{tests}

Rewrite the description in the style of these example descriptions:
{style}

Rules:
- One sentence that starts with "{start}". Keep it short (usually 8 to 25 words) and keep the original wording where you can.
- If the original wording leaves the reference's exact behaviour on these tests unclear or misleading (the return type or format, tuple vs list, the exact strings returned, zero- or one-based positions, inclusive or exclusive bounds, tie-breaking, ordering, what happens in an edge case), state that behaviour briefly, as some examples do. If the original wording is already clear, change little or nothing.
- Describe what the function returns, not how the reference computes it. Do not mention the test values.

Answer with the rewritten description only, on one line."""
MAKE_SHORT = """In a collection of small Python exercises every task was first written as one short sentence. Later some sentences were rewritten so that they say exactly what the author's function returns.
You get an exact sentence and the header of the function. Give back the short sentence as it was first written: everyday words, only what the task is about. Leave out the details that only the exact sentence adds, such as the order of the items, special cases, rounding, or the form of the result, unless the short sentences below also name such things.
Answer with the short sentence alone."""
OPENING = r"(?i)write a (?:python )?function to"
STOP_WORDS = set("write a an the python function to of in and or is are if from by with for its it that which whether find return "
                 "check given using use as on at be each all".split())


def sentence(row):
    return row["prompt"].split("\\n\\nImplement")[0].strip()


def one_line(text):
    return " ".join(re.sub(r"https?://\\S+", "", text).split())


def header(row):
    return row["prompt"].split("Implement this Python function:")[-1].strip()


def opening(row):
    found = re.match(OPENING, sentence(row))
    return found.group() if found else sentence(row).split(" ", 4)[0]


def alike(first, second):
    return len(first & second) / max(1, len(first | second))


# 1. The exact sentence of every solved task. Twelve test descriptions (every fiftieth one) show the style.
STYLE = "\\n".join(f"- {sentence(row)}" for row in list(by_id.values())[::50])
records = run_qwen("exact_think", QWEN3, [
    (row["task_id"], [{"role": "user", "content": MAKE_EXACT.format(
        description=sentence(row), code=row["code"].rstrip(), tests="\\n".join(row["test_list"]), style=STYLE, start=opening(row))}], 1)
    for row in EXAMPLES], 1024)
BOTH = []  # (task id, exact sentence, short sentence, header) of the solved tasks whose program returns results in the sandbox
for row in EXAMPLES:
    text = (records[row["task_id"]]["texts"][0].strip().strip("`").strip().splitlines() or [""])[-1].strip().strip('"')
    if not text.lower().startswith(opening(row).lower()) or len(text.split()) > 45:
        text = sentence(row)
    exact, own = one_line("Write a function to " + re.sub(OPENING + r"\\s*", "", text)), one_line(sentence(row))
    outputs = run_codes(row, ["\\n".join(row["test_imports"]) + "\\n" + row["code"]])[0] if row["inputs"] else None
    if outputs and not all_none(outputs) and len(own) < 260 and exact != own:
        BOTH.append((row["task_id"], exact, own, header(row)))

# 2. The short form of every exact test description.
prompts = {}
for row in EXACT_ROWS:
    near = sorted(BOTH, key=lambda pair: (-alike(words(one_line(sentence(row))), words(pair[1])), pair[0]))[:8]
    prompts[row["task_id"]] = [{"role": "system", "content": MAKE_SHORT}] + [
        message for _, exact, own, head in near[::-1]
        for message in ({"role": "user", "content": f"Exact sentence: {exact}\\nFunction: {head}"}, {"role": "assistant", "content": own})
    ] + [{"role": "user", "content": f"Exact sentence: {one_line(sentence(row))}\\nFunction: {header(row)}"}]
records = run_compare("shorten", "answers", prompts)
content = lambda text: {word for word in re.findall(r"[a-z0-9']+", text.lower()) if word not in STOP_WORDS}
SHORT_FORMS = {}  # task id -> short sentence
for row in EXACT_ROWS:
    texts = [" ".join(text.strip().strip('"').split()) for text in records[row["task_id"]]["texts"]]
    usable = [text for text in texts if re.match(r"(?i)write a (python )?function", text) and len(text) < 300]
    exact = content(one_line(sentence(row)))
    if usable and len(exact & content(usable[0])) / max(1, len(exact)) < 0.85:
        SHORT_FORMS[row["task_id"]] = usable[0]
EXACT_FORMS = {row["task_id"]: row for row in EXACT_ROWS if row["task_id"] in SHORT_FORMS}
print(f"{len(BOTH)} solved tasks in both wordings; a short form for {len(SHORT_FORMS)} of {len(EXACT_ROWS)} exact descriptions")

'''
LAB_STEP = '''# %%
SHORT_FORMS = json.loads(Path("@O/e308/short308.json").read_text()); KEPT_ = set(json.loads(Path("@O/e308/kept308.json").read_text())); SHORT_FORMS = {tid: text for tid, text in SHORT_FORMS.items() if tid in KEPT_}
EXACT_FORMS = {row["task_id"]: row for row in read_jsonl(DATA_DIR / "test.jsonl") if row["task_id"] in SHORT_FORMS}

'''.replace("@O", str(H.parent))
swap("# %% [markdown]\n## 16. Step 11: a slower look at the close cases\n", (LAB_STEP if LAB else STEP) + "# %% [markdown]\n## 16. Step 11: a slower look at the close cases\n")
PROMPT = '''PRECEDENTS = """The sentence comes from a collection of small Python exercises. Each sentence is a short summary of a finished function, so it can leave open what this function really does. For some other tasks of the collection there is also an exact description of what the author's function returns. The most similar ones, first the short sentence, then the exact description:

{lines}

One of the two results above is what the author's own function returns for the new task. Both results are real, so do not work out the values again. Find out which one it is:
1. Say in one line at which point the two results differ.
2. How did the authors settle this kind of point in the examples above{rules}? Name the examples that really speak about it; most of them will not.
3. Which result fits the sentence and these habits better? If no example speaks about the point, take the usual reading of the sentence.

End with one line: "Answer: A" or "Answer: B"."""


def sentence_words(row, text):
    return words(text + " def " + row["prompt"].split("def ")[-1].split("\\n")[0])


FORM_WORDS = {tid: sentence_words(row, SHORT_FORMS[tid]) for tid, row in EXACT_FORMS.items()}


def precedents(row, count=12):
    """The most similar other tasks that exist in both wordings, the most similar one last."""
    target = sentence_words(row, description(row))
    others = [tid for tid in FORM_WORDS if tid != row["task_id"]]
    return sorted(others, key=lambda tid: (-alike(target, FORM_WORDS[tid]), int(tid[5:])))[:count][::-1]


def precedent_prompt(pair, order, rules):
    lines = "\\n".join(f"- {SHORT_FORMS[tid]} -> {description(EXACT_FORMS[tid])}" for tid in precedents(pair["row"]))
    text = PRECEDENTS.replace("{lines}", lines).replace("{rules}", " and in the rules" if rules else "")
    return [{"role": "user", "content": compare_head(pair, order, rules) + "\\n\\n" + text}]


def log_odds(signal):
'''
swap("def log_odds(signal):\n", ("" if "TP" in KINDS else "") + (PROMPT if "TP" in KINDS else "def log_odds(signal):\n"))
if LAB: swap("FORM_WORDS = {tid: sentence_words(row, SHORT_FORMS[tid])", "alike = lambda first, second: len(first & second) / max(1, len(first | second))\nFORM_WORDS = {tid: sentence_words(row, SHORT_FORMS[tid])")
swap('''def possible(key):
    """A rival of a short description needs the support of every kind of evidence."""
    return key.split("|")[0] not in OWN_WORDING or min(SIGNALS[key]) > 0
''', '''def possible(key):
    """A rival of a short description needs the support of the plain programs."""
    return key.split("|")[0] not in OWN_WORDING or SIGNALS[key][1] > 0
''')
a = s[s.index("ASKED = [(f\"{key}|{order}|{number}\", pick_prompt("):s.index("# %% [markdown]\n## 17. Step 12: decision")]
LOOK_T = '''ASKED = [(f"{key}|{order}|{number}", pick_prompt(PAIRS[key], order, rules), 2)
         for key in CLOSE@WHICH for order in ORDERS2 for number, rules in enumerate(rule_sets(key))]
LOOKS = run_qwen("think", QWEN35, ASKED, 1024)
LOOKS = ask_again_for_a_choice("last_line", ASKED, LOOKS)
'''.replace("@WHICH", "" if "T" in KINDS else " if key.split(\"|\")[0] not in OWN_WORDING")
LOOK_TP = '''SHORT_CLOSE = [key for key in CLOSE if key.split("|")[0] in OWN_WORDING]
ASKED_SHORT = [(f"{key}|{order}|0", precedent_prompt(PAIRS[key], order, CHOSEN[key]), 1) for key in SHORT_CLOSE for order in ORDERS2]
LOOKS_SHORT = run_qwen("precedent_q35_think", QWEN35, ASKED_SHORT, 1024)
LOOKS_SHORT = ask_again_for_a_choice("precedent_last_line", ASKED_SHORT, LOOKS_SHORT)
'''
ADD = {("T",): '''for key in CLOSE:
    SIGNALS[key].append(picked(LOOKS, key, len(rule_sets(key))))
''', ("TP",): '''for key in CLOSE:
    short_one = key.split("|")[0] in OWN_WORDING
    SIGNALS[key].append(picked(LOOKS_SHORT, key, 1) if short_one else picked(LOOKS, key, len(rule_sets(key))))
''', ("T", "TP"): '''for key in CLOSE:
    SIGNALS[key].append(picked(LOOKS, key, len(rule_sets(key))))
    if key.split("|")[0] in OWN_WORDING:
        SIGNALS[key].append(picked(LOOKS_SHORT, key, 1))
'''}[tuple(KINDS)]
swap(a, LOOK_T + (LOOK_TP if "TP" in KINDS else "") + ADD + "\n")
swap('''    """The sum of the log-odds with the weights, scaled to the total weight of the plain sum."""
    compared, plain, *others = SIGNALS[key]
    kinds = 3 if key.split("|")[0] in OWN_WORDING else 4
''', '''    """The sum of the log-odds with the weights, scaled to the total weight of the plain sum."""
    compared, plain, *others = SIGNALS[key]
    kinds = @N if key.split("|")[0] in OWN_WORDING else 4
'''.replace("@N", str(2 + len(KINDS))))
swap("EVIDENCE = {key: decision(key) for key in PAIRS if possible(key)}\n", '''def allowed(key):
    """For a short description the slower look@S has to favour the rival as well."""
    slower = SIGNALS[key][2:]
    return possible(key) and (key.split("|")[0] not in OWN_WORDING or (len(slower) > 0 and sum(slower) > 0))


LIMIT = {tid: @L if tid in OWN_WORDING else 3 for tid in {key.split("|")[0] for key in PAIRS}}  # odds that a rival needs
EVIDENCE = {key: decision(key) for key in PAIRS if allowed(key)}
'''.replace("@S", "s together" if len(KINDS) > 1 else "").replace("@L", LIMIT))
swap("    if EVIDENCE[best] >= math.log(3):\n", "    if EVIDENCE[best] >= math.log(LIMIT[tid]):\n")
if not LAB: swap('"reverse_out.jsonl", "think_out.jsonl", "last_line_out.jsonl",\n', '"reverse_out.jsonl", "think_out.jsonl", "last_line_out.jsonl",\n                    "exact_think_out.jsonl", "shorten_out.jsonl"' + (', "precedent_q35_think_out.jsonl", "precedent_last_line_out.jsonl"' if "TP" in KINDS else "") + ",\n")
(H / OUT if not Path(OUT).is_absolute() else Path(OUT)).write_text(s); print(OUT, len(s), "characters", RULE, "lab" if LAB else "")
