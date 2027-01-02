"""E363: the closest decisions are asked once more. Where the sum of the evidence ends near the threshold, a few other answers of the judge could change the decision (task 899: the slower look moved from +1.0 to -0.33 with three or four votes). For these comparisons Qwen3.5-9B answers the
same two questions (steps 9 and 11) again, four times per order with another seed, and all answers count the same. Chosen by the evidence only: exact descriptions within a factor of 27 of the odds 3 : 1; short ones with the support of Coder-7B's completions and an unclear comparison or slower
look. Apply last, after var61.py. Usage: var65.py SOURCE OUT. Generative AI usage: written with Claude."""
import sys; from pathlib import Path
H = Path(__file__).resolve().parent; s = (H / sys.argv[1]).read_text()
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
assert 'return [CHOSEN[key]]' in s, "apply var61.py first"
sub('dtype="bfloat16", seed=2026, **size)', 'dtype="bfloat16",\n              seed=2027 if kind == "more verdicts" else 2026, **size)')
sub('''                            "verdicts": SamplingParams(n=2, temperature=0.7, top_p=0.8, top_k=20, max_tokens=900)}[kind]
''', '''                            "verdicts": SamplingParams(n=2, temperature=0.7, top_p=0.8, top_k=20, max_tokens=900),
                            "more verdicts": SamplingParams(n=4, temperature=0.7, top_p=0.8, top_k=20, max_tokens=900)}[kind]
''')
sub('                if kind == "verdicts":  # the text', '                if kind.endswith("verdicts"):  # the text')
sub('enable_prefix_caching=True, seed=2026, max_model_len=int(max_context),', 'enable_prefix_caching=True, seed=rows[0].get("seed", 2026), max_model_len=int(max_context),')
sub('''"""prompts: list of (id, messages, n) or (id, messages, n, {"think": tokens, "answer": tokens}). Returns''', '''"""prompts: list of (id, messages, n) or (id, messages, n, {"think": tokens, "answer": tokens, "seed": number}). Returns''')
sub('''    """Mean over the four answers of P(only''', '''    """Mean over the answers of P(only''')
sub('''

EVIDENCE = {key: decision(key) for key in PAIRS if possible(key)}
''', '''

# %% [markdown]
## 18. The closest decisions are asked once more

Where the sum ends near the threshold, a few other answers could change the decision. So for these comparisons Qwen3.5-9B answers the same two questions (steps 9 and 11) again, four times per order and with another random seed, and all its answers count the same. Exact descriptions: every rival whose odds are within a factor of 27 of the threshold. Short descriptions, where every kind of evidence has to agree: every rival that Coder-7B's completions support, but whose comparison or slower look is not clear.

# %%
def unsure(key):
    """Could a few other answers change what happens to this rival?"""
    compared, plain, *others = SIGNALS[key]
    if key.split("|")[0] not in OWN_WORDING:
        return abs(decision(key) - math.log(3)) < math.log(27)
    return plain > 0 and (abs(compared) < 0.5 or bool(others) and abs(others[0]) <= 0.5)


UNSURE = [key for key in PAIRS if unsure(key)]
MORE = run_compare("again", "more verdicts", {f"{key}|{order}": compare_prompt(PAIRS[key], order, CHOSEN[key])
                                              for key in UNSURE for order in ORDERS2})
for key in UNSURE:  # four answers before, eight now
    SIGNALS[key][0] = (SIGNALS[key][0] + 2 * verdict(MORE, key)) / 3
STILL = [key for key in UNSURE if key.split("|")[0] not in OWN_WORDING or min(SIGNALS[key][:2]) > 0]
MORE_LOOKS = run_qwen("again_think", QWEN35, [(f"{key}|{order}|0", pick_prompt(PAIRS[key], order, CHOSEN[key]), 4, {"seed": 2027})
                                              for key in STILL for order in ORDERS2], 1024)
for key in STILL:
    ids = [f"{key}|{order}|0" for order in ORDERS2]
    every = {i: {"texts": MORE_LOOKS[i]["texts"] + (LOOKS[i]["texts"] if i in LOOKS else [])} for i in ids}
    SIGNALS[key][3 if key in REVERSE else 2:] = [picked(every, key, 1)]
print(f"{len(UNSURE)} comparisons of {len({key.split('|')[0] for key in UNSURE})} tasks were asked once more")

EVIDENCE = {key: decision(key) for key in PAIRS if possible(key)}
''')
(H / sys.argv[2]).write_text(s); print(len(s), "characters"); compile("\n".join(c.split("\n", 1)[1] for c in s.split("# %%") if c.strip() and not c.startswith(" [markdown]")), "var65", "exec")
