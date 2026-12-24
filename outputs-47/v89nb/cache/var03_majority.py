"""E303: variant of the notebook source with the disputed tasks worked out by hand. Both reasoning models read the description and up to three calls on which the programs' results differ and work out the return values without a program (four
answers each). Used as one more kind of evidence between the results of programs (signal "hand" in cache/comp_*.json; how it enters the decision is chosen in score89.py, kind H). A result by hand is never an answer itself: the homework
asks for the outputs of executed programs. If at least two of the eight answers give a complete result that no program returns (or, call by call, at least half of them agree on values that no program returns together), both models write general programs that read the description in this way (E306); what these programs really
return can become a new rival. Usage: var03.py -> cache/nb89_src_hand.py. Written with Claude."""
import sys
from pathlib import Path
H = Path(__file__).resolve().parent; s = (H / (sys.argv[1] if len(sys.argv) > 1 else "nb89_src.py")).read_text()
a = '''print(f"{len(PAIRS)} comparisons for {len({key.split('|')[0] for key in PAIRS})} test tasks")
'''
assert s.count(a) == 1
b = '''               ("7B chat", CODER_CODES[tid]), ("7B plain", PLAIN_CODES[tid])]
'''
assert s.count(b) == 1
s = s.replace(b, b[:-2] + ''', ("reasoning", HAND_CODES.get(tid, []))]
''')
b = '''def rivals(row):
'''
assert s.count(b) == 1
s = s.replace(b, "HAND_CODES = {}  # programs written after the results by hand (below)\n\n\n" + b)
s = s.replace(a, a + '''
BY_HAND = ("You work out by hand exactly what a Python function described in words returns. For each call, first decide what every "
           "part of the description means for this input, then find the exact return value (type, order, formatting). Do not write a "
           "program. Answer with one line per call, in the given order, exactly in the form\\nCall 1: VALUE\\nwhere VALUE is a Python "
           "literal. Write nothing after these lines.")


def telling_calls(answer, others):
    """Up to three calls that tell the results of the programs apart, short ones first."""
    row, answer = others[0]["row"], json.loads(answer_key(answer))
    left = [{i for i, (a, b) in enumerate(zip(answer, json.loads(pair["key"]))) if answer_key([a]) != answer_key([b])} for pair in others]
    left = [calls for calls in left if calls]
    every, chosen = set().union(*left), []
    size = lambda i: (len(row["inputs"][i]) + len(json.dumps(answer[i])), i)
    while left and len(chosen) < 3:
        chosen.append(min(every - set(chosen), key=lambda i: (-sum(i in calls for calls in left), size(i))))
        left = [calls for calls in left if chosen[-1] not in calls]
    return sorted(chosen + sorted(every - set(chosen), key=size)[:max(0, 3 - len(chosen))])


def hand_prompt(row, calls):
    lines = [f"Call {n}: {row['entry_point']}" + re.sub(r",\\s*\\)$", ")", row["inputs"][i].strip()) for n, i in enumerate(calls, 1)]
    return [{"role": "system", "content": BY_HAND}, {"role": "user", "content": row["prompt"].rstrip() + "\\n\\n" + "\\n".join(lines)}]


def as_output(value):
    """A Python value in the form in which the sandbox reports the results of the programs."""
    if isinstance(value, (set, frozenset)):
        return sorted((as_output(item) for item in value), key=lambda item: json.dumps(item, sort_keys=True))
    if isinstance(value, (list, tuple)):
        return [as_output(item) for item in value]
    if isinstance(value, dict):
        return {key if isinstance(key, str) else json.dumps(as_output(key)): as_output(item) for key, item in value.items()}
    return value


def hand_values(text, calls):
    """{number of the call: value in Python form} from the lines "Call 1: VALUE"."""
    values = {}
    for number, value in re.findall(r"(?m)^\\W*Call (\\d+)\\W*?:[ \\t]*(.+?)[ \\t]*$", text):
        try:
            if 1 <= int(number) <= len(calls):
                values[calls[int(number) - 1]] = ast.literal_eval(value.strip("`* "))
        except (ValueError, SyntaxError, TypeError, MemoryError, RecursionError):
            continue
    return values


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


OTHERS = {}
for key, pair in PAIRS.items():
    OTHERS.setdefault(key.split("|")[0], []).append(pair)
HAND_CALLS = {tid: telling_calls(FINAL[tid][1], others) for tid, others in OTHERS.items()}
HAND = {tid: [] for tid in OTHERS}
for name, model in (("hand_qwen3_think", QWEN3), ("hand_qwen35_think", QWEN35)):
    records = run_qwen(name, model, [(tid, hand_prompt(others[0]["row"], HAND_CALLS[tid]), 4) for tid, others in OTHERS.items()], 1024)
    for tid in OTHERS:
        HAND[tid] += [hand_values(text, HAND_CALLS[tid]) for text in records[tid]["texts"]]


def hand_signal(key):
    """a and b: how many of the answers by hand give the other result and the answer of step 6. The log-odds become log((a + 1) / (b + 1))."""
    tid, a, b = key.split("|")[0], 0.0, 0.0
    answer, other = FINAL[tid][1], PAIRS[key]["outputs"]
    calls = [i for i in HAND_CALLS[tid] if answer_key([answer[i]]) != answer_key([other[i]])]
    for values in HAND[tid]:
        seen = [i for i in calls if i in values]
        if seen:
            a += sum(close(as_output(values[i]), other[i]) for i in seen) / len(seen)
            b += sum(close(as_output(values[i]), answer[i]) for i in seen) / len(seen)
    return (a - b) / (a + b + 2)


FIT = """Another reader worked out by hand, from the description alone, what these calls return:

{results}

These values may contain a mistake, but they show how this reader understands the description. Write a general function that follows the description and understands it in this way. Do not copy these values into the program and do not treat these calls as special cases."""


def new_by_hand(tid, least=2, most=2):
    """Results that the answers by hand give and that no program returns: lists of (number of the call, value in Python form). Either complete results of at least two answers or, if there are none, the values on which at least half of
    the answers agree, call by call: a slip in one long result does not spoil the others."""
    row, found = OTHERS[tid][0]["row"], {}
    known = [json.loads(key) for key in rivals(row)[1]] + [FINAL[tid][1]]
    if len(HAND_CALLS[tid]) == len(row["inputs"]):
        for values in HAND[tid]:
            if len(values) == len(row["inputs"]):
                outputs = [as_output(values[i]) for i in range(len(values))]
                if not all_none(outputs) and not any(close(outputs, other) for other in known):
                    found.setdefault(answer_key(outputs), []).append(sorted(values.items()))
    ranked = [same[0] for same in sorted(found.values(), key=lambda same: -len(same)) if len(same) >= least]
    if not ranked:
        agreed = []
        for i in HAND_CALLS[tid]:
            given = [values[i] for values in HAND[tid] if i in values]
            counts = Counter(answer_key([as_output(value)]) for value in given)
            if counts and counts.most_common(1)[0][1] >= max(least, len(HAND[tid]) / 2):
                agreed.append((i, next(value for value in given if answer_key([as_output(value)]) == counts.most_common(1)[0][0])))
        if agreed and not all_none([as_output(value) for _, value in agreed]) and not any(all(close(as_output(value), other[i]) for i, value in agreed) for other in known):
            ranked = [agreed]
    return [values for values in ranked[:most] if len(repr(values)) < 1500]


def fit_prompt(row, values):
    lines = call_texts(row)
    results = "\\n".join(f"{lines[i]} returns {value!r}" for i, value in values)
    return [{"role": "user", "content": with_calls(row) + "\\n\\n" + FIT.format(results=results) + "\\n\\n"
                                        + QWEN3_TASK.format(entry=row["entry_point"])}]


def copies_results(code, values):
    """General form check: a program that contains one of the longer results literally is not used."""
    text = re.sub(r"\\s", "", code)
    return any(isinstance(value, (list, tuple, set, dict)) and len(value) > 2 and re.sub(r"\\s", "", repr(value))[1:-1] in text for _, value in values)


NEW_BY_HAND = {f"{tid}|{number}": (OTHERS[tid][0]["row"], values) for tid in OTHERS for number, values in enumerate(new_by_hand(tid))}
print(f"{len(NEW_BY_HAND)} new results by hand for {len({key.split('|')[0] for key in NEW_BY_HAND})} tasks")
for name, model in (("fit_qwen3_think", QWEN3), ("fit_qwen35_think", QWEN35)):
    records = run_qwen(name, model, [(key, fit_prompt(row, values), 4) for key, (row, values) in NEW_BY_HAND.items()], 2048)
    for key, (row, values) in NEW_BY_HAND.items():
        codes = [clean_code(text, row) for text in records[key]["texts"]]
        HAND_CODES.setdefault(row["task_id"], []).extend(code for code in codes if code and not copies_results(code, values))
for tid in HAND_CODES:  # the comparisons of these tasks once more, now with the results of the new programs
    PAIRS = {key: pair for key, pair in PAIRS.items() if key.split("|")[0] != tid}
    PAIRS.update(comparable(rival_pairs(OTHERS[tid][0]["row"])))
''')
(H / (sys.argv[2] if len(sys.argv) > 2 else "cache/nb89_src_hand.py")).write_text(s); print(len(s), "characters")
