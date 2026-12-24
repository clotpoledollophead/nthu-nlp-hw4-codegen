def telling_calls(answer, pairs):
    """Up to three calls that tell the results of the programs apart, short ones first."""
    row, answer = pairs[0]["row"], json.loads(answer_key(answer))
    left = [{i for i, (a, b) in enumerate(zip(answer, json.loads(pair["key"]))) if answer_key([a]) != answer_key([b])}
            for pair in pairs]
    left = [calls for calls in left if calls]
    every, chosen = set().union(*left), []
    size = lambda i: (len(row["inputs"][i]) + len(json.dumps(answer[i])), i)
    while left and len(chosen) < 3:
        chosen.append(min(every - set(chosen), key=lambda i: (-sum(i in calls for calls in left), size(i))))
        left = [calls for calls in left if chosen[-1] not in calls]
    return sorted(chosen + sorted(every - set(chosen), key=size)[:max(0, 3 - len(chosen))])


def hand_prompt(row, calls):
    lines = [f"Call {number}: {shown_calls(row)[i]}" for number, i in enumerate(calls, 1)]
    return [{"role": "system", "content": BY_HAND},
            {"role": "user", "content": row["prompt"].rstrip() + "\n\n" + "\n".join(lines)}]


def hand_values(text, calls):
    """{number of the call: value in Python form} from the lines "Call 1: VALUE"."""
    values = {}
    for number, value in re.findall(r"(?m)^\W*Call (\d+)\W*?:[ \t]*(.+?)[ \t]*$", text):
        try:
            if 1 <= int(number) <= len(calls):
                values[calls[int(number) - 1]] = ast.literal_eval(value.strip("`* "))
        except (ValueError, SyntaxError, TypeError, MemoryError, RecursionError):
            continue
    return values


def as_output(value):
    """A Python value in the form in which the sandbox reports the results of the programs."""
    if isinstance(value, (set, frozenset)):
        return sorted((as_output(item) for item in value), key=lambda item: json.dumps(item, sort_keys=True))
    if isinstance(value, (list, tuple)):
        return [as_output(item) for item in value]
    if isinstance(value, dict):
        return {key if isinstance(key, str) else json.dumps(as_output(key)): as_output(item) for key, item in value.items()}
    return value


def close(a, b):
    """Equal results; decimals that were worked out by hand may be rounded."""
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        try:
            return a == b or abs(a - b) <= 1e-6 * max(1.0, abs(b))
        except OverflowError:
            return False
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(map(close, a, b))
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(close(a[key], b[key]) for key in a)
    return type(a) is type(b) and a == b


def complete_results(tid):
    """Results for all calls of a task that at least two of the eight answers by hand give: {result: [values, ...]}."""
    found = {}
    for values in HAND[tid]:
        if len(values) == len(DISPUTED[tid][0]["row"]["inputs"]):
            values = [values[i] for i in range(len(values))]
            found.setdefault(answer_key([as_output(value) for value in values]), []).append(values)
    return {key: same for key, same in found.items() if len(same) >= 2}


def new_results(tid):
    """At most two of these results that no program returns, as lists of the values in Python form."""
    known = [json.loads(key) for key in rivals(DISPUTED[tid][0]["row"])[1]] + [FINAL[tid][1]]
    new = []
    for same in sorted(complete_results(tid).values(), key=lambda same: -len(same)):
        outputs = [as_output(value) for value in same[0]]
        if not all_none(outputs) and not any(close(outputs, other) for other in known):
            new.append(same[0])
    return [values for values in new[:2] if len(repr(values)) < 1500]


def fit_prompt(row, values):
    results = "\n".join(f"{call} returns {value!r}" for call, value in zip(shown_calls(row), values))
    return [{"role": "user", "content": with_calls(row) + "\n\n" + FIT.format(results=results) + "\n\n"
                                        + QWEN3_TASK.format(entry=row["entry_point"])}]


def repair_prompt(row, values, code):
    """The program with the values worked out by hand and its own ones side by side."""
    lines = []
    for i, (call, value) in enumerate(zip(shown_calls(row), values)):
        seen = python_form(row, code, i)
        lines.append(f"{call}\n  the reader: {short(repr(value))}\n  the program: "
                     + ("an error, or no result in time" if seen is None else short(seen)))
    return [{"role": "user", "content": with_calls(row) + "\n\n" + MEND.format(code=fenced(code), results="\n".join(lines))
                                        + "\n\n" + QWEN3_TASK.format(entry=row["entry_point"])}]


def agreeing(row, values, code):
    """For each call: does the program return what was worked out by hand?"""
    outputs = run_codes(row, [code])[0] or [None] * len(values)
    return [close(output, as_output(value)) for output, value in zip(outputs, values)]


def copies_values(row, values, code):
    """Form check, the same for every task: does the program contain one of the longer values literally, or the arguments of two
    or more of the calls?"""
    text, constants, named = re.sub(r"\s", "", code), set(), 0
    if any(isinstance(value, (list, tuple, set, dict)) and len(value) > 2
           and re.sub(r"\s", "", repr(value))[1:-1] in text for value in values):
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


def usable(row, values, code):
    return all(agreeing(row, values, code)) and not copies_values(row, values, code)


def programs_in(record, row):
    return [code for text in record["texts"] if (code := clean_code(text, row))]


def repair(name, model, own, other):
    """Up to three rounds in which a model corrects programs until one returns the values worked out by hand: per round and
    result the two best programs that it has not seen yet and that return different results, two answers each. own: the
    programs of this model, other: those of the other model."""
    shown = {key: set() for key in own}
    for number in range(1, 4):
        prompts = {}
        for key, (row, values) in NEW_BY_HAND.items():
            if any(usable(row, values, code) for code in own[key]):
                continue
            for code in sorted(own[key][::-1] + other[key], key=lambda code: -sum(agreeing(row, values, code))):
                result = output_key(run_codes(row, [code])[0])
                if result not in shown[key] and sum(i.startswith(key + "|") for i in prompts) < 2:
                    shown[key].add(result)
                    prompts[f"{key}|{len(prompts)}"] = (key, code)
        if not prompts:
            break
        records = run_qwen(f"mend{number}_{name}_think", model, [(i, repair_prompt(*NEW_BY_HAND[key], code), 2, LONGER)
                                                                 for i, (key, code) in prompts.items()], 7168)
        for i, (key, _) in prompts.items():
            own[key] += programs_in(records[i], NEW_BY_HAND[key][0])


# 1. Both reasoning models work out the calls that tell the results of the programs apart.
DISPUTED = {}  # exact descriptions with different results: task id -> its comparisons
for key, pair in EXACT_PAIRS.items():
    DISPUTED.setdefault(key.split("|")[0], []).append(pair)
HAND_CALLS = {tid: telling_calls(FINAL[tid][1], pairs) for tid, pairs in DISPUTED.items()}
HAND = {tid: [] for tid in DISPUTED}
for name, model in (("hand_qwen3_think", QWEN3), ("hand_qwen35_think", QWEN35)):
    records = run_qwen(name, model, [(tid, hand_prompt(pairs[0]["row"], HAND_CALLS[tid]), 4)
                                     for tid, pairs in DISPUTED.items()], 1024)
    for tid in DISPUTED:
        HAND[tid] += [hand_values(text, HAND_CALLS[tid]) for text in records[tid]["texts"]]
HAND_TWICE.update({tid: set(complete_results(tid)) for tid in DISPUTED})
NEW_BY_HAND = {f"{tid}|{number}": (DISPUTED[tid][0]["row"], values)
               for tid in DISPUTED for number, values in enumerate(new_results(tid))}
print(f"{len(NEW_BY_HAND)} results by hand that no program returns, for {len({key.split('|')[0] for key in NEW_BY_HAND})} tasks")

# 2. Both write programs that follow the same understanding, and correct the ones that return something else.
WRITTEN = {}
for name, model in (("fit_qwen3_think", QWEN3), ("fit_qwen35_think", QWEN35)):
    records = run_qwen(name, model, [(key, fit_prompt(row, values), 4) for key, (row, values) in NEW_BY_HAND.items()], 2048)
    WRITTEN[name] = {key: programs_in(records[key], row) for key, (row, values) in NEW_BY_HAND.items()}
first_q3, first_q35 = ({key: list(codes) for key, codes in programs.items()} for programs in WRITTEN.values())
repair("q3", QWEN3, WRITTEN["fit_qwen3_think"], first_q35)
repair("q35", QWEN35, WRITTEN["fit_qwen35_think"], first_q3)

# 3. Only results that an executed program returns become rivals.
for key, (row, values) in NEW_BY_HAND.items():
    found = [code for programs in WRITTEN.values() for code in programs[key] if usable(row, values, code)]
    if found:
        HAND_CODES.setdefault(row["task_id"], []).extend(found)
print(f"{sum(map(len, HAND_CODES.values()))} programs return such a result, for {len(HAND_CODES)} tasks")
PAIRS = {**SHORT_PAIRS, **all_pairs(EXACT_ROWS)}
print(f"{len(PAIRS)} comparisons with the new results")
