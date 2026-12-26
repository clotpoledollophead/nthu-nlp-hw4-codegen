# %% [markdown]
## 18. Step 13: a second file for the second final submission

# %%
SECOND = dict(ANSWERS)  # task id -> outputs of the second file: step 12's answers, except where a looser rule below applies


def weighted_sum(found, kinds):
    """The same sum as in decision(), for a list of signals: comparison, plain programs, others."""
    compared, plain, *others = found
    total = log_odds(plain) + SAME_MODEL * sum(log_odds(signal) for signal in [compared, *others])
    return total * kinds / (1 + SAME_MODEL * (kinds - 1))


# Part 1: short descriptions that step 12 left as they were. The slower look is asked with twelve other tasks of the
# collection as examples, each with a short and an exact sentence. Two of the three models write the missing sentences.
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
PRECEDENTS = """The sentence comes from a collection of small Python exercises. Each sentence is a short summary of a finished function, so it can leave open what this function really does. For some other tasks of the collection there is also an exact description of what the author's function returns. The most similar ones, first the short sentence, then the exact description:

{lines}

One of the two results above is what the author's own function returns for the new task. Both results are real, so do not work out the values again. Find out which one it is:
1. Say in one line at which point the two results differ.
2. How did the authors settle this kind of point in the examples above{rules}? Name the examples that really speak about it; most of them will not.
3. Which result fits the sentence and these habits better? If no example speaks about the point, take the usual reading of the sentence.

End with one line: "Answer: A" or "Answer: B"."""
OPENING = r"(?i)write a (?:python )?function to"
STOP_WORDS = set("write a an the python function to of in and or is are if from by with for its it that which whether find return "
                 "check given using use as on at be each all".split())


def sentence(row):
    return row["prompt"].split("\n\nImplement")[0].strip()


def one_line(text):
    return " ".join(re.sub(r"https?://\S+", "", text).split())


def function_line(row):
    return row["prompt"].split("Implement this Python function:")[-1].strip()


def opening(row):
    found = re.match(OPENING, sentence(row))
    return found.group() if found else sentence(row).split(" ", 4)[0]


def alike(first, second):
    return len(first & second) / max(1, len(first | second))


def content_words(text):
    return {word for word in re.findall(r"[a-z0-9']+", text.lower()) if word not in STOP_WORDS}


# 1a. Qwen3-8B sees every solved task with its program and tests and writes the exact sentence. Twelve test descriptions
# (every fiftieth one, without any answer) show the style.
STYLE = "\n".join(f"- {sentence(row)}" for row in list(by_id.values())[::50])
EXACT_TEXTS = run_qwen("exact_think", QWEN3, [
    (row["task_id"], [{"role": "user", "content": MAKE_EXACT.format(
        description=sentence(row), code=row["code"].rstrip(), tests="\n".join(row["test_list"]), style=STYLE, start=opening(row))}], 1)
    for row in EXAMPLES], 1024)
BOTH = []  # (task id, exact sentence, short sentence, header) of the solved tasks whose own program runs in the sandbox
for row in EXAMPLES:
    text = (EXACT_TEXTS[row["task_id"]]["texts"][0].strip().strip("`").strip().splitlines() or [""])[-1].strip().strip('"')
    if not text.lower().startswith(opening(row).lower()) or len(text.split()) > 45:
        text = sentence(row)
    exact, brief = one_line("Write a function to " + re.sub(OPENING + r"\s*", "", text)), one_line(sentence(row))
    outputs = run_codes(row, ["\n".join(row["test_imports"]) + "\n" + row["code"]])[0] if row["inputs"] else None
    if outputs and not all_none(outputs) and len(brief) < 260 and exact != brief:
        BOTH.append((row["task_id"], exact, brief, function_line(row)))

# 1b. With the eight most similar of these pairs as examples, Qwen3.5-9B turns every exact test description back into the
# short sentence that it may have been. These sentences are only used as examples for other tasks. The task itself is
# always asked with its original description.
SHORTEN = {}
for row in EXACT_ROWS:
    nearest = sorted(BOTH, key=lambda pair: (-alike(words(one_line(sentence(row))), words(pair[1])), pair[0]))[:8]
    SHORTEN[row["task_id"]] = [{"role": "system", "content": MAKE_SHORT}] + [
        message for _, exact, brief, line in nearest[::-1]
        for message in ({"role": "user", "content": f"Exact sentence: {exact}\nFunction: {line}"}, {"role": "assistant", "content": brief})
    ] + [{"role": "user", "content": f"Exact sentence: {one_line(sentence(row))}\nFunction: {function_line(row)}"}]
SHORT_TEXTS = run_compare("shorten", "answers", SHORTEN)
SHORT_FORMS = {}  # task id -> short sentence, if it leaves out enough of the exact one
for row in EXACT_ROWS:
    texts = [" ".join(text.strip().strip('"').split()) for text in SHORT_TEXTS[row["task_id"]]["texts"]]
    fitting = [text for text in texts if re.match(r"(?i)write a (python )?function", text) and len(text) < 300]
    exact = content_words(one_line(sentence(row)))
    if fitting and len(exact & content_words(fitting[0])) / max(1, len(exact)) < 0.85:
        SHORT_FORMS[row["task_id"]] = fitting[0]
EXACT_FORMS = {row["task_id"]: row for row in EXACT_ROWS if row["task_id"] in SHORT_FORMS}
print(f"{len(BOTH)} solved tasks in both wordings; a short form for {len(SHORT_FORMS)} of {len(EXACT_ROWS)} exact descriptions")


def sentence_words(row, text):
    return words(text + " def " + row["prompt"].split("def ")[-1].split("\n")[0])


FORM_WORDS = {tid: sentence_words(row, SHORT_FORMS[tid]) for tid, row in EXACT_FORMS.items()}


def precedents(row, count=12):
    """The most similar other tasks that exist in both wordings, the most similar one last."""
    target = sentence_words(row, description(row))
    others = [tid for tid in FORM_WORDS if tid != row["task_id"]]
    return sorted(others, key=lambda tid: (-alike(target, FORM_WORDS[tid]), int(tid[5:])))[:count][::-1]


def precedent_prompt(pair, order, rules):
    lines = "\n".join(f"- {SHORT_FORMS[tid]} -> {description(EXACT_FORMS[tid])}" for tid in precedents(pair["row"]))
    text = PRECEDENTS.replace("{lines}", lines).replace("{rules}", " and in the rules" if rules else "")
    return [{"role": "user", "content": compare_head(pair, order, rules) + "\n\n" + text}]


# 1c. The decision needs the support of the plain programs and of this slower look, but not of the quick comparison. The
# odds have to be at least 6 : 1 instead of 3 : 1.
OPEN_KEYS = [key for key in PAIRS if key.split("|")[0] in OWN_WORDING and key.split("|")[0] not in changed
             and SIGNALS[key][1] > 0 and sum(log_odds(signal) for signal in SIGNALS[key][:2]) >= math.log(1 / 9)]
ASKED_SHORT = [(f"{key}|{order}|0", precedent_prompt(PAIRS[key], order, CHOSEN[key]), 1) for key in OPEN_KEYS for order in ORDERS2]
LOOKS_SHORT = run_qwen("precedent_q35_think", QWEN35, ASKED_SHORT, 1024)
LOOKS_SHORT = ask_again_for_a_choice("precedent_last_line", ASKED_SHORT, LOOKS_SHORT)
for tid in dict.fromkeys(key.split("|")[0] for key in OPEN_KEYS):
    looks = {key: picked(LOOKS_SHORT, key, 1) for key in OPEN_KEYS if key.split("|")[0] == tid}
    sums = {key: weighted_sum([*SIGNALS[key][:2], look], 3) for key, look in looks.items() if look > 0}
    best = max(sums, key=sums.get, default=None)
    if best and sums[best] >= math.log(6):
        SECOND[tid] = PAIRS[best]["outputs"]
part1 = [tid for tid in SECOND if answer_key(SECOND[tid]) != answer_key(ANSWERS[tid])]
print(f"Part 1: {len(OPEN_KEYS)} comparisons of {len({key.split('|')[0] for key in OPEN_KEYS})} short descriptions; "
      f"changed: {' '.join(part1) or 'none'}")

# Part 2: exact descriptions for which the model chose the rule "named order". This rule gets its own text for them, as
# "named answers" did in step 9. Only these comparisons and their slower looks are asked again. The rest is as in step 12.
EXACT_RULES["named order"] = (
    "An exact description names the order of the items whenever a list or a tuple of them comes back (in order, sorted "
    "by, preserving ...): it is followed exactly. If it asks for distinct items and names no order, the function "
    "returns a set, and the items of a set are shown sorted by their text.",
    "\"to return the distinct remainders\" returns a set; the remainders 9, 10 and 2 are shown as [10, 2, 9], because "
    "the text '10' comes before '2', and '2' before '9'.")
ORDER_RULE = next(i for i, (name, *_) in enumerate(RULES) if name == "named order")
AGAIN = [key for key in PAIRS if key.split("|")[0] not in OWN_WORDING and ORDER_RULE in CHOSEN[key]]
ORDER_VERDICTS = {}
for name, kind, ask, keys in (
        ("order_rules", "verdicts", compare_prompt, [key for key in AGAIN if not in_steps(key)]),
        ("order_steps", "long verdicts", steps_prompt, [key for key in AGAIN if in_steps(key)])):
    if keys:
        ORDER_VERDICTS.update(run_compare(name, kind, {
            f"{key}|{order}": ask(PAIRS[key], order, CHOSEN[key]) for key in keys for order in ORDERS2}))
AGAIN_SIGNALS = {key: [verdict(ORDER_VERDICTS, key), *signals(key)[1:]] for key in AGAIN}
CLOSE_AGAIN = [key for key in AGAIN if sum(log_odds(signal) for signal in AGAIN_SIGNALS[key]) >= math.log(1 / 9)]
ASKED_AGAIN = [(f"{key}|{order}|0", pick_prompt(PAIRS[key], order, CHOSEN[key]), 2) for key in CLOSE_AGAIN for order in ORDERS2]
LOOKS_AGAIN = run_qwen("order_think", QWEN35, ASKED_AGAIN, 1024)
LOOKS_AGAIN = ask_again_for_a_choice("order_last_line", ASKED_AGAIN, LOOKS_AGAIN)
for key in CLOSE_AGAIN:
    AGAIN_SIGNALS[key].append(picked(LOOKS_AGAIN, key, 1))
TASK_ROWS = {row["task_id"]: row for row in TEST}
for tid in dict.fromkeys(key.split("|")[0] for key in AGAIN):
    sums = {key: weighted_sum(AGAIN_SIGNALS[key], 4) if key in AGAIN_SIGNALS else EVIDENCE[key]
            for key in PAIRS if key.split("|")[0] == tid}
    best = max(sums, key=sums.get)
    outputs = PAIRS[best]["outputs"] if sums[best] >= math.log(3) else FINAL[tid][1]
    SECOND[tid] = both_outcomes(TASK_ROWS[tid], BY_TRYING.get(tid, outputs))
part2 = [tid for tid in SECOND if tid not in part1 and answer_key(SECOND[tid]) != answer_key(ANSWERS[tid])]
print(f"Part 2: {len(AGAIN)} comparisons of {len({key.split('|')[0] for key in AGAIN})} exact descriptions; "
      f"changed: {' '.join(part2) or 'none'}")
write_submission(OUTPUT_DIR / "submission_second.csv", SECOND)
print(f"Total time of this run: {(time.time() - NOTEBOOK_START) / 60:.1f} min")
