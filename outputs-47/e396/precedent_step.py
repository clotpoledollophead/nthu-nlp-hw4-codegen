# Draft of the notebook step "examples of both wordings" (E396: the slower look with 12 precedents). Uses the notebook's own names: TRAIN, DEV, by_id, EXAMPLES, EXACT_ROWS, OWN_ROWS, description, words, run_qwen, run_compare. Written with Claude.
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


def sentence(row):
    return row["prompt"].split("\n\nImplement")[0].strip()


def one_line(text):
    return " ".join(re.sub(r"https?://\S+", "", text).split())


def header(row):
    return row["prompt"].split("Implement this Python function:")[-1].strip()


def opening(row):
    found = re.match(OPENING, sentence(row))
    return found.group() if found else sentence(row).split(" ", 4)[0]


# 1. Qwen3-8B, which sees the program and its tests, writes the exact sentence of every solved task.
STYLE = "\n".join(f"- {sentence(row)}" for row in list(by_id.values())[::50])
records = run_qwen("exact_think", QWEN3, [
    (row["task_id"], [{"role": "user", "content": MAKE_EXACT.format(
        description=sentence(row), code=row["code"].rstrip(), tests="\n".join(row["test_list"]), style=STYLE, start=opening(row))}], 1)
    for row in EXAMPLES], 1024)
BOTH = []  # (task id, exact sentence, short sentence, header), for the tasks whose own program returns a result for every call
for row in EXAMPLES:
    text = (records[row["task_id"]]["texts"][0].strip().strip("`").strip().splitlines() or [""])[-1].strip().strip('"')
    if not text.lower().startswith(opening(row).lower()) or len(text.split()) > 45:
        text = sentence(row)
    exact, own = one_line("Write a function to " + re.sub(OPENING + r"\s*", "", text)), one_line(sentence(row))
    if RUNS[row["task_id"]] and len(own) < 260 and exact != own:
        BOTH.append((row["task_id"], exact, own, header(row)))

# 2. With the eight most similar of these pairs as examples, Qwen3.5-9B turns every exact test description back into a short one.
prompts = {}
for row in EXACT_ROWS:
    target = words(one_line(sentence(row)))
    near = sorted(BOTH, key=lambda pair: (-len(target & words(pair[1])) / max(1, len(target | words(pair[1]))), pair[0]))[:8]
    prompts[row["task_id"]] = [{"role": "system", "content": MAKE_SHORT}] + [
        message for _, exact, own, head in near[::-1]
        for message in ({"role": "user", "content": f"Exact sentence: {exact}\nFunction: {head}"}, {"role": "assistant", "content": own})
    ] + [{"role": "user", "content": f"Exact sentence: {one_line(sentence(row))}\nFunction: {header(row)}"}]
records = run_compare("shorten", "answers", prompts)
