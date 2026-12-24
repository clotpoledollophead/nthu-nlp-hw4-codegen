"""E333: three better versions of the author question of E331 for the short descriptions ("which result does the function return that the volunteer had in front of them?"). In E331 758 of 932 answers were cut at 900 tokens while the
model still worked out the functions by hand, so the verdict was forced too early. author_room: the same question, no checking by hand, up to 2,000 tokens; author_code: the typical program of each result is shown, so that nothing has to be
worked out; author_think: the same with the programs, in thinking mode. The signals are stored as au_room, au_code, au_think (kinds ER, ES, ET in score89.py). One text for all short descriptions. Usage: var33.py SOURCE OUT. Written with Claude."""
import sys
from pathlib import Path
H = Path(__file__).resolve().parent; s = (H / sys.argv[1]).read_text()
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
# --- the worker: verdicts with more room
sub('''"verdicts": SamplingParams(n=2, temperature=0.7, top_p=0.8, top_k=20, max_tokens=900)}[kind]''', '''"verdicts": SamplingParams(n=2, temperature=0.7, top_p=0.8, top_k=20, max_tokens=900),
                            "long verdicts": SamplingParams(n=2, temperature=0.7, top_p=0.8, top_k=20, max_tokens=2000)}[kind]''')
sub('if kind == "verdicts":  # the text up to', 'if kind.endswith("verdicts"):  # the text up to')
# --- the questions, after the reverse test (its cell defines typical_programs)
a = '''# %% [markdown]
## 14. Step 11: a slower look at the close cases
'''
sub(a, '''# %%
COLLECTION = """The sentence comes from a collection of many small Python exercises. Each one was written by a volunteer who had a finished function in front of them and summed it up in one sentence. Often the function is the usual short solution known from tutorials and exercise pages. The sentence names the problem but is loose about what this one function really does: whether the thing itself or its length, sum or position comes back, which items are taken together, what happens with repeated items, what stands for "nothing found", and in which form the result comes."""
WHICH = """Which of the two did the volunteer have in front of them when they wrote this sentence, named the function and its parameters like this, and chose these calls? Think of how this problem is usually solved in tutorials and exercises, not only of the literal words. The sentence can be loose; the function decides."""
AUTHOR_ROOM = COLLECTION + """

One of the two results above is what the volunteer's own function returns. Find out which one:
1. For each result, say in one line what a function that returns these values does, and write the usual short Python function for it. The values are right, so do not check them by hand.
2. """ + WHICH + """

End with one line: "Correct: A" or "Correct: B"."""
AUTHOR_CODE = COLLECTION + """

These two functions give the two results. Others wrote them, so their style and the names inside do not count, only what they return.

Function A:
{a}

Function B:
{b}

One of them returns the same as the volunteer's own function. Find out which one:
1. Say in one line for each function what it returns, and on which point the two differ.
2. """ + WHICH + """

End with one line: "{end}: A" or "{end}: B"."""


def author_prompt(pair, order, end=None):
    text = AUTHOR_ROOM
    if end:
        old, new = (fenced((typical_programs(pair["codes"][side], 1) or ["# too long to show"])[0]) for side in ("old", "new"))
        a, b = (old, new) if order == "old first" else (new, old)
        text = AUTHOR_CODE.replace("{end}", end).replace("{a}", a).replace("{b}", b)
    return [{"role": "user", "content": compare_head(pair, order, []) + "\\n\\n" + text}]


SHORT_PAIRS = {key: pair for key, pair in PAIRS.items() if key.split("|")[0] in OWN_WORDING}
AU_CODE = run_compare("author_code", "verdicts", {f"{key}|{order}": author_prompt(pair, order, "Correct") for key, pair in SHORT_PAIRS.items() for order in ORDERS2})
AU_ROOM = run_compare("author_room", "long verdicts", {f"{key}|{order}": author_prompt(pair, order) for key, pair in SHORT_PAIRS.items() for order in ORDERS2})
AU_THINK = run_qwen("author_think", QWEN35, [(f"{key}|{order}|0", author_prompt(pair, order, "Answer"), 2) for key, pair in SHORT_PAIRS.items() for order in ORDERS2], 2048)

''' + a)
(H / sys.argv[2]).write_text(s); print(len(s), "characters")
