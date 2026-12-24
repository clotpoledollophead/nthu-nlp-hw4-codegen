"""E359 as a step of the notebook (8d): eight more programs of each reasoning model for the exact descriptions whose programs disagree, with the prompts of steps 2 and 4: four with temperature 0.6 and another seed, four with temperature 1.0 (several temperatures reach more tasks than one,
arXiv 2510.02611). They are no votes. A result that at least a tenth of these sixteen programs return (two programs) and that is not yet a rival is one more rival for step 9, at most two per task. The answers are those of e359/ (collect89.py finds them by the prompt).
Apply after var63.py. Usage: var66.py SOURCE OUT. Generative AI usage: written with Claude."""
import sys; from pathlib import Path
H = Path(__file__).resolve().parent; s = (H / sys.argv[1]).read_text()
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
sub('''    sampling = dict(temperature=0.6, top_p=0.95, top_k=20)
''', '''    sampling = dict(temperature=rows[0].get("temperature", 0.6), top_p=0.95, top_k=20)
''')
if 'seed=rows[0].get("seed", 2026)' not in s: sub('enable_prefix_caching=True, seed=2026, max_model_len=int(max_context),', 'enable_prefix_caching=True, seed=rows[0].get("seed", 2026), max_model_len=int(max_context),')
sub('''NAME_CODES = {}  # task id -> programs for the header with neutral names (step 8c)
''', '''NAME_CODES = {}  # task id -> programs for the header with neutral names (step 8c)
MORE_CODES = {}  # task id -> more programs of the reasoning models (step 8d)
''')
sub('''    known, more = set(programs), run_codes(row, NAME_CODES.get(tid, []))  # step 8c: at most two more results
    for code, outputs in zip(NAME_CODES.get(tid, []), more):
        if outputs and not all_none(outputs) and answer_key(outputs) not in known:  # known results keep their programs
            programs.setdefault(answer_key(outputs), []).append(code)
            first.setdefault(answer_key(outputs), outputs)
    keys += [key for key, share in sorted(shares(more).items(), key=lambda item: -item[1])
             if share >= 0.1 and key != answer and key not in keys][:2]
''', '''    for codes in (NAME_CODES.get(tid, []), MORE_CODES.get(tid, [])):  # steps 8c and 8d: at most two more results each
        known, more = set(programs), run_codes(row, codes)
        for code, outputs in zip(codes, more):
            if outputs and not all_none(outputs) and answer_key(outputs) not in known:  # known results keep their programs
                programs.setdefault(answer_key(outputs), []).append(code)
                first.setdefault(answer_key(outputs), outputs)
        keys += [key for key, share in sorted(shares(more).items(), key=lambda item: -item[1])
                 if share >= 0.1 and key != answer and key not in keys][:2]
''')
a = '''print(f"{sum(map(len, NAME_CODES.values()))} programs for {len(NAME_CODES)} neutral headers: {len(PAIRS) - before} more comparisons")
'''
sub(a, a + '''
# %% [markdown]
## 13c. Step 8d: more programs of the reasoning models

With more programs per task, at least one of them is right more often: when we drew one to four of the saved programs of each reasoning model at random, every further program brought the right result to about one more task in 170. So for the exact descriptions whose programs disagree, Qwen3-8B and Qwen3.5-9B answer the prompts of steps 2 and 4 again, eight times each: four times with another random seed and four times with temperature 1.0, because several temperatures reach more tasks than more samples of one.

These programs are no votes either. A result that at least two of the sixteen return is one more rival for step 9, at most two per task.

# %%
for name, model in (("more_qwen3", QWEN3), ("more_qwen35", QWEN35)):
    for seed, temperature in ((2027, 0.6), (2028, 1.0)):
        records = run_qwen(f"{name}_{seed}_think", model, [
            (tid, chat_qwen(row), 4, {"seed": seed, "temperature": temperature}) for tid, row in EXACT_DISPUTED.items()], 2048)
        for tid, row in EXACT_DISPUTED.items():
            MORE_CODES.setdefault(tid, []).extend(filter(None, (clean_code(text, row) for text in records[tid]["texts"])))
before = len(PAIRS)
PAIRS = {**SHORT_PAIRS, **all_pairs(EXACT_ROWS)}
print(f"{sum(map(len, MORE_CODES.values()))} more programs of the reasoning models: {len(PAIRS) - before} more comparisons")
''')
(H / sys.argv[2]).write_text(s); print(len(s), "characters"); compile("\\n".join(c.split("\\n", 1)[1] for c in s.split("# %%") if c.strip() and not c.startswith(" [markdown]")).replace("\\\\n", "\\n") if False else "\n".join(c.split("\n", 1)[1] for c in s.split("# %%") if c.strip() and not c.startswith(" [markdown]")), "var66", "exec")
