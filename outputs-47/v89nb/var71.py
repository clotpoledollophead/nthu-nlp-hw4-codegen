"""E368 as a part of step 8: for the short descriptions Coder-7B also continues the beginning of a tutorial page (three possible forms, make368.py). A result that a tenth of the 40 programs of one form returns is one more rival, at most two per task; the rivals of the version before stay as they are.
With "evidence" the share of a result in the plain completions is the mean over all forms (the file with solved examples and the pages) instead of the file alone. Usage: var71.py SOURCE OUT FORM[,FORM ...] [evidence]. Generative AI usage: written with Claude."""
import sys; from pathlib import Path
H = Path(__file__).resolve().parent; s = (H / sys.argv[1]).read_text(); FORMS = sys.argv[3].split(","); EV = "evidence" in sys.argv[4:]
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
FORM = {"page": '"page": lambda row: exercise_page(row) + f"## Solution\\n\\n{FENCE}python\\n"', "recite": '"recite": lambda row: exercise_page(row) + "## Explanation\\n\\n"', "header": '"header": program_file'}
NOTE = {"page": "an exercise page that ends where the solution begins", "recite": "an exercise page that goes on with an explanation, so that the model first writes down what such a page would say and then the program", "header": "a program file whose comments give the problem, up to the first line of the function"}
page = [f for f in FORMS if f != "header"]
CODE = '''
# %% [markdown]
**Tutorial pages.** Many short descriptions read like exercises of a programming tutorial: what the author meant (a constant, what comes back if nothing is found, an unusual definition) is the habit of such pages, not of the solved examples above. So for the short descriptions Coder-7B also continues ''' + "; or ".join(NOTE[f] for f in FORMS) + '''. The description is copied word for word, there are no solved examples, no results of calls and no names of web sites, and the text is the same for every task. 40 programs per form.

# %%
FENCE = "`" * 3


def signature_of(row):
    return row["prompt"].split("def ")[-1].split("\\n")[0].strip().rstrip(":").strip()


def plain_calls(row):
    return [shorten(re.sub(r",\\s*\\)$", ")", call), 150) for call in call_texts(row)[:4]]

''' + ('''
def exercise_page(row):
    calls = "".join(call + "\\n" for call in plain_calls(row))
    return (f"# Python exercises with solutions\\n\\n## Exercise\\n\\n{description(row)}\\n\\nFunction: `{signature_of(row)}`\\n\\n"
            f"Calls:\\n\\n{FENCE}python\\n{calls}{FENCE}\\n\\n")

''' if page else "") + ('''
def program_file(row):
    calls = "".join(f"# {call}\\n" for call in plain_calls(row))
    return (f"# Python3 program for the following problem:\\n# {description(row)}\\n#\\n{calls}\\n"
            f"# Function to solve the problem\\ndef {signature_of(row)}:\\n")

''' if "header" in FORMS else "") + '''
def page_program(form, row, text):
    """The program in a continuation: up to the end of its code block, with the first line that the prompt already gave."""
    if form == "recite":
        text = text.partition(f"{FENCE}python\\n")[2]
    text = f"def {signature_of(row)}:\\n" + text if form == "header" else text
    return add_imports(text.split("\\n" + FENCE)[0].strip("\\n"))


PAGE_FORMS = {''' + ",\n              ".join(FORM[f] for f in FORMS) + '''}
PAGE_CODES = {row["task_id"]: {} for row in OWN_ROWS}  # task id -> form -> programs
for form, make in PAGE_FORMS.items():
    records = run_compare(f"plain_{form}", "plain", {row["task_id"]: make(row) for row in OWN_ROWS}, CODER_VLLM)
    for row in OWN_ROWS:
        PAGE_CODES[row["task_id"]][form] = [page_program(form, row, text) for text in records[row["task_id"]]["texts"]]
'''
a = '''OTHER_PLAIN = {name: plain_codes(f"plain_{name}", model, OWN_ROWS) for name, model in (("qwen35", QWEN35), ("qwen3", QWEN3))}
'''
sub(a, a + CODE)
if "NAME_CODES" in s:
    sub('''    keys += [key for key, share in sorted(shares(more).items(), key=lambda item: -item[1])
             if share >= 0.1 and key != answer and key not in keys][:2]
''', '''    keys += [key for key, share in sorted(shares(more).items(), key=lambda item: -item[1])
             if share >= 0.1 and key != answer and key not in keys][:2]
    keys += page_rivals(row, keys + [answer], programs, first)
''')
else:
    sub('''    keys = [key for key, _ in support.most_common() if key in strong and key != answer][:6]
''', '''    keys = [key for key, _ in support.most_common() if key in strong and key != answer][:6]
    keys += page_rivals(row, keys + [answer], programs, first)
''')
sub('''def rivals(row):
''', '''def page_rivals(row, known, programs, first):
    """At most two more results for a short description: those of at least a tenth of the programs of one tutorial page."""
    best = Counter()
    for codes in PAGE_CODES.get(row["task_id"], {}).values():
        found = run_codes(row, codes)
        for code, outputs in zip(codes, found):
            if outputs and not all_none(outputs):
                programs.setdefault(answer_key(outputs), []).append(code)
                first.setdefault(answer_key(outputs), outputs)
        for key, share in shares(found).items():
            best[key] = max(best[key], share)
    return [key for key, share in best.most_common() if share >= 0.1 and key not in known][:2]


def rivals(row):
''')
if EV:
    sub('''    plain = shares(run_codes(pair["row"], PLAIN_CODES[tid]))
    found = [sum(judged) / len(judged), plain.get(pair["key"], 0) - plain.get(answer_key(FINAL[tid][1]), 0)]
''', '''    forms = [shares(run_codes(pair["row"], codes)) for codes in [PLAIN_CODES[tid], *PAGE_CODES.get(tid, {}).values()]]
    plain = [found.get(pair["key"], 0) - found.get(answer_key(FINAL[tid][1]), 0) for found in forms]
    found = [sum(judged) / len(judged), sum(plain) / len(plain)]
''')
(H / sys.argv[2]).write_text(s); print(len(s), "characters"); compile("\n".join(c.split("\n", 1)[1] for c in s.split("# %%") if c.strip() and not c.startswith(" [markdown]")), "var71", "exec")
