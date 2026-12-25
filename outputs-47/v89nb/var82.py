"""E403: the quick comparison (step 9) with up to four calls (var81.py) also shows calls on which both programs return the same result, as long as fewer than four calls are shown. So far the judge only sees where the results differ, not what the two programs have in common. Used on top of var81.py; the same for every task, no answer is computed. Usage: var82.py SOURCE OUT. Written with Claude."""
import sys
from pathlib import Path
s = Path(sys.argv[1]).read_text()
def swap(a, b):
    global s
    assert s.count(a) == 1, a; s = s.replace(a, b)
swap('''    """Two results of a task, each given as (outputs, programs), in Python form for every call on which they differ."""
    calls = [i for i, (a, b) in enumerate(zip(first[0], second[0])) if answer_key([a]) != answer_key([b])]
''', '''    """Two results of a task, each given as (outputs, programs), in Python form for every call on which they differ. If these are
    fewer than four calls, also for the shortest calls on which they agree, up to four calls together."""
    calls = [i for i, (a, b) in enumerate(zip(first[0], second[0])) if answer_key([a]) != answer_key([b])]
    equal = sorted(set(range(len(first[0]))) - set(calls), key=lambda i: (len(row["inputs"][i]) + len(answer_key([first[0][i]])), i))
    equal = sorted(equal[:max(0, 4 - len(calls))])
''')
swap('''    return {"row": row, "outputs": second[0], "key": answer_key(second[0]), "old": old, "new": new,
''', '''    both = dict(zip(equal, sandbox_pool.map(lambda i: python_form(row, shortest(first[1]), i), equal)))
    return {"row": row, "outputs": second[0], "key": answer_key(second[0]), "old": old, "new": new,
            "both": {i: value for i, value in both.items() if value is not None},
''')
swap('''    """Description, function header and both results for some of the calls on which they differ (at most the given number)."""
''', '''    """Description, function header and both results for some of the calls on which they differ (at most the given number). If
    more than two calls may be shown, the places that are left go to calls with the same result."""
''')
swap('''    return (row["prompt"].rstrip() + "\\n\\nTwo programs were written for this description. They return different results, "
            "for example:\\n\\n" + lines)
''', '''    text = (row["prompt"].rstrip() + "\\n\\nTwo programs were written for this description. They return different results, "
            "for example:\\n\\n" + lines)
    if most > 2 and pair["both"]:
        text += "\\n\\nFor the other calls they return the same result:\\n\\n" + "\\n".join(
            f"{short(shown_calls(row)[i])}\\n  Both results: {short(value)}" for i, value in pair["both"].items())
    return text
''')
Path(sys.argv[2]).write_text(s); print(sys.argv[2], len(s), "characters")
