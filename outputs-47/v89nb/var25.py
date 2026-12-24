"""E325: results worked out by hand that no program returns yet. Until now the two reasoning models got one attempt to write a program that understands the description in the same way, with 6,144 tokens of reasoning (96 of 256 answers were cut).
Now the program runs, the model sees where it departs from the values by hand, and corrects it (up to three rounds per model, 10,240 tokens). Only a program that really returns the values by hand and names neither the values nor the arguments of the
calls becomes a source of a rival. E327: a complete result that two answers by hand give needs only one program, from any step, to be a rival (before: a tenth of the 40 programs of Coder-7B). Usage: var25.py SOURCE OUT (SOURCE: with var03.py's step by hand). Generative AI usage: written with Claude."""
import sys; from pathlib import Path
H = Path(__file__).resolve().parent; s = (H / sys.argv[1]).read_text()
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
if 'row.get("think", THINK)' not in s:  # the same three changes as in var17.py: a prompt may bring its own limits
    sub("[SamplingParams(n=row[\"n\"], max_tokens=THINK, stop_token_ids=[end], **sampling)", "[SamplingParams(n=row[\"n\"], max_tokens=row.get(\"think\", THINK), stop_token_ids=[end], **sampling)")
    sub("answers = llm.generate(second, SamplingParams(n=1, max_tokens=ANSWER, **sampling), use_tqdm=False)", "answers = llm.generate(second, [SamplingParams(n=1, max_tokens=chunk[index].get(\"answer\", ANSWER), **sampling)\n                                            for index, _ in owner], use_tqdm=False)")
    sub('''    """prompts: list of (id, messages, n). Returns {id: record}. A prompt without an answer is an error if required;
''', '''    """prompts: list of (id, messages, n) or (id, messages, n, {"think": tokens, "answer": tokens}). Returns {id: record}. A
    prompt without an answer is an error if required;
''')
    sub('''"".join(json.dumps({"id": i, "messages": m, "n": n}) + "\\n" for i, m, n in todo))''', '''"".join(json.dumps({"id": i, "messages": m, "n": n, **(limits[0] if limits else {})}) + "\\n"
                                  for i, m, n, *limits in todo))''')
# E327: a complete result that at least two of the eight answers by hand give is a rival as soon as one program really returns it, also below a tenth of the programs of Coder-7B
sub('HAND_CODES = {}  # programs written after the results by hand (below)\n', 'HAND_CODES = {}  # programs written after the results by hand (below)\nHAND_TWICE = {}  # task id -> complete results that at least two answers by hand give (below)\n')
sub('            if source == "reasoning" or share >= 0.1:\n', '            if source == "reasoning" or share >= 0.1 or key in HAND_TWICE.get(tid, ()):\n')
a = s.index('def copies_results(code, values):'); b = s.index("for tid in HAND_CODES:  # the comparisons of these tasks once more")
NEW = '''MEND = """Another reader worked out by hand, from the description alone, what these calls return. The program below was written to follow the same understanding, but it returns other values:

{code}

{results}

Take the smallest of these calls and find the rule by which the reader's value comes about: work through the description for this call step by step until every item of the value is explained, and check the rule with the other calls. Then go through the program for the same call, find the step at which it departs from this rule, and correct it, or write the program anew. The program has to be general: do not copy these values into it and do not treat these calls as special cases."""
LONGER = {"think": 10240, "answer": 1536}


def copies_results(code, values, row):
    """General form check: a program that contains one of the longer results literally, or the arguments of two or more of the
    calls, is not used."""
    text, constants, named = re.sub(r"\\s", "", code), set(), 0
    if any(isinstance(value, (list, tuple, set, dict)) and len(value) > 2 and re.sub(r"\\s", "", repr(value))[1:-1] in text for value in values):
        return True
    for node in ast.walk(ast.parse(code)):
        if isinstance(node, (ast.Constant, ast.List, ast.Tuple, ast.Set, ast.Dict)):
            try:
                constants.add(repr(ast.literal_eval(node)))
            except (ValueError, TypeError):
                continue
    for source in row["inputs"]:
        try:
            arguments = [value for value in ast.literal_eval(source) if value not in (0, 1, 2, -1, "", None)]
        except (ValueError, SyntaxError, TypeError):
            continue
        named += bool(arguments) and all(repr(value) in constants for value in arguments)
    return named > 1


def agreeing(row, code, values):
    """For each call: does the program return what was worked out by hand?"""
    outputs = run_codes(row, [code])[0] or [None] * len(values)
    return [close(output, as_output(value)) for output, value in zip(outputs, values)]


def mend_prompt(row, values, code):
    lines = []
    for i, (call, value) in enumerate(zip(call_texts(row), values)):
        seen = python_form(row, code, i)
        lines.append(re.sub(r",\\s*\\)$", ")", call) + f"\\n  the reader: {short(repr(value))}\\n  the program: "
                     + ("an error, or no result in time" if seen is None else short(seen)))
    return [{"role": "user", "content": with_calls(row) + "\\n\\n" + MEND.format(code=fenced(code), results="\\n".join(lines)) + "\\n\\n"
                                        + QWEN3_TASK.format(entry=row["entry_point"])}]


for tid in OTHERS:
    counts = Counter()
    for values in HAND[tid]:
        if len(values) == len(OTHERS[tid][0]["row"]["inputs"]):
            counts[answer_key([as_output(values[i]) for i in range(len(values))])] += 1
    HAND_TWICE[tid] = {key for key, number in counts.items() if number >= 2}
NEW_BY_HAND = {f"{tid}|{number}": (OTHERS[tid][0]["row"], values) for tid in OTHERS for number, values in enumerate(new_by_hand(tid))}
print(f"{len(NEW_BY_HAND)} new results by hand for {len({key.split('|')[0] for key in NEW_BY_HAND})} tasks")
FIRST_TRY, WRITTEN = {}, {key: [] for key in NEW_BY_HAND}
for name, model in (("fit_qwen3_think", QWEN3), ("fit_qwen35_think", QWEN35)):
    records = run_qwen(name, model, [(key, fit_prompt(row, values), 4) for key, (row, values) in NEW_BY_HAND.items()], 2048)
    FIRST_TRY[name] = {key: [code for text in records[key]["texts"] if (code := clean_code(text, row))]
                       for key, (row, values) in NEW_BY_HAND.items()}
for (name, first), other, model in zip(FIRST_TRY.items(), reversed(FIRST_TRY.values()), (QWEN3, QWEN35)):
    own, shown = {key: list(codes) for key, codes in first.items()}, {key: set() for key in NEW_BY_HAND}
    for number in range(1, 4):
        prompts = {}
        for key, (row, values) in NEW_BY_HAND.items():
            if any(all(agreeing(row, code, values)) and not copies_results(code, values, row) for code in own[key]):
                continue
            ranked = sorted(own[key][::-1] + other[key], key=lambda code: -sum(agreeing(row, code, values)))
            for code in ranked:  # the two best programs that this model has not corrected yet, with different results
                result = output_key(run_codes(row, [code])[0])
                if result not in shown[key] and sum(i.startswith(key + "|") for i in prompts) < 2:
                    shown[key].add(result)
                    prompts[f"{key}|{len(prompts)}"] = (key, code)
        if not prompts:
            break
        records = run_qwen(f"mend{number}_{'q3' if model is QWEN3 else 'q35'}_think", model,
                           [(i, mend_prompt(*NEW_BY_HAND[key], code), 2, LONGER) for i, (key, code) in prompts.items()], 7168)
        for i, (key, _) in prompts.items():
            own[key] += [code for text in records[i]["texts"] if (code := clean_code(text, NEW_BY_HAND[key][0]))]
    for key, codes in own.items():
        WRITTEN[key] += codes
for key, (row, values) in NEW_BY_HAND.items():
    good = [code for code in WRITTEN[key] if all(agreeing(row, code, values)) and not copies_results(code, values, row)]
    if good:
        HAND_CODES.setdefault(row["task_id"], []).extend(good)
print(f"programs that return a new result by hand: {sum(map(len, HAND_CODES.values()))} for {len(HAND_CODES)} tasks: {' '.join(HAND_CODES)}")
'''
s = s[:a] + NEW + s[b:]
sub('for tid in HAND_CODES:  # the comparisons of these tasks once more, now with the results of the new programs', 'for tid in OTHERS:  # the comparisons once more, now with the results of the new programs')
(H / sys.argv[2]).write_text(s); print(len(s), "characters")
