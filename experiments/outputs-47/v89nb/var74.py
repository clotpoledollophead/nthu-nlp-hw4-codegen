"""E333 / version 96: the author question as one more kind of evidence for the short descriptions ("which of the two results does the function return that the volunteer had in front of them?"). The text is the one of var33.py (author_room), the same for every task; the sentence, header, calls and results are shown word for word as in step 9.
The rule comes from ../e369/choose369.py (practice set and labelled tasks), given here as options: T = the slower look stays a kind of evidence for short descriptions; LIMIT = odds that the sum needs; agree = every kind has to speak for the rival, sum = only the sum counts.
With "agree" the question is only asked where all other kinds already speak for the rival, because nothing else can be replaced. Usage: var74.py SOURCE OUT LIMIT agree|sum [T]. Generative AI usage: written with Claude."""
import sys
from pathlib import Path
H = Path(__file__).resolve().parent; s = (H / sys.argv[1]).read_text(); LIMIT, AGREE, SLOW = int(sys.argv[3]), sys.argv[4] == "agree", "T" in sys.argv[5:]; assert sys.argv[4] in ("agree", "sum")
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
# --- the worker: verdicts with more room
sub('''"verdicts": SamplingParams(n=2, temperature=0.7, top_p=0.8, top_k=20, max_tokens=900)''', '''"verdicts": SamplingParams(n=2, temperature=0.7, top_p=0.8, top_k=20, max_tokens=900),
                            "long verdicts": SamplingParams(n=2, temperature=0.7, top_p=0.8, top_k=20, max_tokens=2000)''')
sub('if kind == "verdicts":  # the text up to', 'if kind.endswith("verdicts"):  # the text up to')
# --- the question
where = '''[key for key in PAIRS if key.split("|")[0] in OWN_WORDING and possible(key)]''' if AGREE else '''[key for key in PAIRS if key.split("|")[0] in OWN_WORDING]'''
CELL = '''# %%
AUTHOR = """The sentence comes from a collection of many small Python exercises. Each one was written by a volunteer who had a finished function in front of them and summed it up in one sentence. Often the function is the usual short solution known from tutorials and exercise pages. The sentence names the problem but is loose about what this one function really does: whether the thing itself or its length, sum or position comes back, which items are taken together, what happens with repeated items, what stands for "nothing found", and in which form the result comes.

One of the two results above is what the volunteer's own function returns. Find out which one:
1. For each result, say in one line what a function that returns these values does, and write the usual short Python function for it. The values are right, so do not check them by hand.
2. Which of the two did the volunteer have in front of them when they wrote this sentence, named the function and its parameters like this, and chose these calls? Think of how this problem is usually solved in tutorials and exercises, not only of the literal words. The sentence can be loose; the function decides.

End with one line: "Correct: A" or "Correct: B"."""


def author_prompt(pair, order):
    return [{"role": "user", "content": compare_head(pair, order, []) + "\\n\\n" + AUTHOR}]


SHORT_PAIRS = ''' + where + '''
AUTHOR_SAYS = run_compare("author", "long verdicts", {f"{key}|{order}": author_prompt(PAIRS[key], order)
                                                      for key in SHORT_PAIRS for order in ORDERS2})
for key in SHORT_PAIRS:
    SIGNALS[key].append(verdict(AUTHOR_SAYS, key))


'''
MD = '''# %% [markdown]
## 16b. Step 11b: which function did the author write?

@@AUTHOR_TEXT@@


'''
a = "# %% [markdown]\n## 17. Step 12: decision\n"; sub(a, MD + CELL + a)
# --- the decision
sub("    kinds = 3 if key.split(\"|\")[0] in OWN_WORDING else 4\n", "    kinds = len(SIGNALS[key])\n" if AGREE and SLOW else "    kinds = len(SIGNALS[key]) if key.split(\"|\")[0] in OWN_WORDING else 4\n")
if not SLOW:  # the slower look only for the exact descriptions
    sub("CLOSE = [key for key in PAIRS if possible(key) and evidence(key) >= math.log(1 / 9)]", "CLOSE = [key for key in PAIRS if key.split(\"|\")[0] not in OWN_WORDING and evidence(key) >= math.log(1 / 9)]")
if not AGREE: sub("EVIDENCE = {key: decision(key) for key in PAIRS if possible(key)}", "EVIDENCE = {key: decision(key) for key in PAIRS}")
if LIMIT != 3: sub("    if EVIDENCE[best] >= math.log(3):", f"    if EVIDENCE[best] >= math.log({LIMIT} if tid in OWN_WORDING else 3):")
(H / sys.argv[2]).write_text(s); print(len(s), "characters; rule for the short descriptions:", "J P", "T" if SLOW else "", "author,", "every kind agrees," if AGREE else "sum only,", f"{LIMIT}:1")
