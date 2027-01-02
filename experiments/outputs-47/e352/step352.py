EASIER = """Write eight new calls of this function on which the two programs will probably differ for the same reason, but which are as easy as possible to work out in the head: short lists with two to four items, short words, small whole numbers. Use other values than above, and keep the number, the order and the kinds of the arguments. No argument may be empty, and no call may be a mistake.

Write one call per line, like {name}(...), and nothing else."""


def easier_prompt(pair):
    return [{"role": "user", "content": compare_text(pair, "old first") + "\n\n" + EASIER.format(name=pair["row"]["entry_point"])}]


def same_kind(new, old):
    """Is a new argument of the same kind as a given one? An item of a collection must be of the kind of one of the given items."""
    if isinstance(new, bool) or isinstance(old, bool):
        return type(new) is type(old)
    if isinstance(old, (int, float)):
        return isinstance(new, (int, float))
    if type(new) is not type(old):
        return False
    if not old or not hasattr(old, "__len__"):
        return True
    if isinstance(old, dict):
        return bool(new) and same_kind(list(new), list(old)) and same_kind(list(new.values()), list(old.values()))
    return bool(new) and (isinstance(old, (str, bytes)) or all(any(same_kind(a, b) for b in old) for a in new))


def written_calls(row, texts):
    """The calls that a model wrote, in the form of row["inputs"]: only values, with arguments of the same kinds as in one of the given calls."""
    given, found = [ast.literal_eval(source) for source in row["inputs"]], {}
    for line in "\n".join(texts).splitlines():
        start = line.find(row["entry_point"] + "(")
        for end in [m.end() for m in re.finditer(r"\)", line)] if start >= 0 else []:
            try:
                call = ast.parse(line[start:end].strip(), mode="eval").body
                values = tuple(ast.literal_eval(value) for value in call.args)
            except (ValueError, SyntaxError, TypeError, AttributeError, MemoryError, RecursionError):
                continue
            if not call.keywords and values not in given and any(len(values) == len(old) and all(map(same_kind, values, old))
                                                                 for old in given):
                found.setdefault(repr(values))
            break
    return list(found)


def call_forms(row, code, calls):
    """What a program returns for each of these calls, written as Python writes it; None where it fails."""
    lines = (run_in_sandbox(["-c", CALL_RUNNER, json.dumps([code, row["entry_point"], calls])], **LIMITS).stdout or "").splitlines()
    results = []
    for line in lines:
        try:
            results.append(json.loads(line).get("ok"))
        except ValueError:
            break
    return (results + [None] * len(calls))[:len(calls)]


def form_key(form):
    """A result in Python form as the vote sees it, None if it is not a plain value."""
    try:
        return answer_key([as_output(ast.literal_eval(form))])
    except (ValueError, SyntaxError, TypeError, MemoryError, RecursionError):
        return None


def difference(a, b):
    """How two results differ: their kinds, and for two lists or texts which one is longer and whether only the order differs."""
    a, b = (json.loads(form_key(form))[0] for form in (a, b))
    kinds = tuple("number" if isinstance(x, float) else type(x).__name__ for x in (a, b))
    if kinds[0] != kinds[1] or not isinstance(a, (list, str)):
        return kinds
    items = [sorted(json.dumps(item) for item in x) for x in (a, b)]
    return (*kinds, (len(a) > len(b)) - (len(a) < len(b)), items[0] == items[1])


def side_programs(codes):
    """The five most frequent programs of a result and its shortest one, which is shown to nobody but writes the result."""
    return list(dict.fromkeys([shortest(codes), *[code for code, _ in Counter(codes).most_common(5)]]))


def easier_pair(pair, calls, ran):
    """The same two results on at most two of the new calls: calls on which all programs of either side agree with each other and the two
    sides differ. Calls on which the results differ in the same way as on a given call come first, then short ones."""
    row, found = pair["row"], []
    ways = {difference(pair["old"][i], pair["new"][i]) for i in pair["old"] if form_key(pair["old"][i]) and form_key(pair["new"][i])}
    sides = [[ran[row["task_id"], code] for code in side_programs(pair["codes"][side])] for side in ("old", "new")]
    for number, call in enumerate(calls):
        forms = [[results[number] for results in side] for side in sides]
        keys = [{form_key(form) if form is not None else None for form in side} for side in forms]
        if any(len(side) > 1 or None in side for side in keys) or keys[0] == keys[1]:
            continue
        a, b = forms[0][0], forms[1][0]
        found.append((difference(a, b) not in ways, len(call) + len(a) + len(b), number, a, b))
    chosen = sorted(sorted(found)[:2], key=lambda item: item[2])
    return {"row": {**row, "inputs": [calls[item[2]] for item in chosen]}, "old": {i: item[3] for i, item in enumerate(chosen)},
            "new": {i: item[4] for i, item in enumerate(chosen)}, "same_way": [not item[0] for item in chosen], "found": len(found)}
