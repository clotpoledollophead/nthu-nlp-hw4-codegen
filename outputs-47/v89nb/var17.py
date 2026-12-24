"""Version 91: variant of the notebook source with more programs for the exact descriptions whose programs disagree (new rivals for step 9, never votes). Parts, chosen on the command line after they have passed their rules:
direct (E292: phrase by phrase, Qwen3.5-9B thinking), direct7b (E292b: the same prompt, 40 answers of Coder-7B), readings (E297: three readings per answer), longer (E294: up to 24,576 tokens of reasoning where at least half of the eight
reasoning answers were cut), names and names7b (E315: neutral names in the header, written by Qwen3.5-9B; the source has to contain var15.py's NEUTRAL or gets it here), plain (E295: plain completions of the two Qwen models also for exact descriptions),
x:names:MODEL:ROWS:N: neutral names in the header for another model (q35, q3) or, also with 7b (N = 40), for the exact descriptions on which all programs agree; a new result of such a task needs the support of the comparison, the reverse test and the slower look.
nocalls7b and cpp7b (E324: Coder-7B without the example calls, and by way of a C++ program), types7b and namescpp7b (E328: the types of all arguments first; neutral names and C++ in one prompt),
anchor7b (E329: at every token the description counts more, by the difference to the same prompt without it; needs a worker of its own),
rules (E317: the prompt of step 4 plus the at most three rules that the first comparisons of the task named most often),
reports (E319: a report of what a typical program of the answer and of the two strongest rivals really does, compared with the description before the function is written once more).
x:PROMPT:MODEL:ROWS:N (E320, methods of the first round extended): N answers of q35 or q3 (thinking) to the prompt direct, rules, both (phrase by phrase with the chosen rules) or reports, for the exact descriptions with different results (exact) or for those on which all programs agree (agreed).
The prompts are the ones of the experiments, so collect89.py finds their saved answers by the hash of the text. Usage: var17.py SOURCE OUT PART [PART ...]. Generative AI usage: written with Claude."""
import re, sys; from pathlib import Path
H = Path(__file__).resolve().parent; SRC, OUT, PARTS = H / sys.argv[1], H / sys.argv[2], sys.argv[3:]; s = SRC.read_text(); MORE = [x.split(":")[1:] for x in PARTS if x.startswith("x:")]; PARTS = [x for x in PARTS if not x.startswith("x:")]
assert all(len(x) == 4 and x[0] in ("direct", "rules", "both", "reports", "names") and x[1] in ("q35", "q3", "7b") and (x[1] != "7b" or x[0] == "names" and x[3] == "40") and x[2] in ("exact", "agreed") and x[3].isdigit() for x in MORE), MORE
for x in MORE:  # what an extension builds on
    assert x[2] == "exact" or x[0] in ("direct", "names"), "only the prompts without chosen rules and reports exist for the tasks without different results"
    PARTS += [q for q in {"direct": ["direct"], "rules": ["rules"], "both": ["direct", "rules"], "reports": ["reports"], "names": ["names7b"] * ("names" not in PARTS)}[x[0]] if q not in PARTS]
assert PARTS and set(PARTS) <= {"direct", "direct7b", "readings", "longer", "names", "names7b", "nocalls7b", "cpp7b", "types7b", "namescpp7b", "anchor7b", "plain", "rules", "reports"}, PARTS
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
def text_of(path, name="ASK"):
    """The prompt text of the experiment, taken from its script, so that nothing is retyped."""
    t = (H.parent / path).read_text(); m = re.search(rf'(?ms)^{name} = """(.*?)"""', t); return m[1]
def anchor_worker():
    """The sampler of e329/anchor329.py as a worker of the notebook (same function, reads {"id", "full", "bare"} with chat messages)."""
    t = (H.parent / "e329/anchor329.py").read_text(); body = t[t.index("@torch.inference_mode()"):t.index("def main():")].rstrip("\n"); main = (H / "anchor_main.txt").read_text()
    return "# Generative AI usage: written with help from Claude (Anthropic).\nimport json, math, sys\n\nimport torch\n\n\n" + body + "\n\n\n" + main
# --- the reasoning worker: a prompt may bring its own limits
if 'row.get("think", THINK)' not in s:  # var25.py makes the same three changes
    sub("[SamplingParams(n=row[\"n\"], max_tokens=THINK, stop_token_ids=[end], **sampling)", "[SamplingParams(n=row[\"n\"], max_tokens=row.get(\"think\", THINK), stop_token_ids=[end], **sampling)")
    sub("answers = llm.generate(second, SamplingParams(n=1, max_tokens=ANSWER, **sampling), use_tqdm=False)", "answers = llm.generate(second, [SamplingParams(n=1, max_tokens=chunk[index].get(\"answer\", ANSWER), **sampling)\n                                            for index, _ in owner], use_tqdm=False)")
    sub('''    """prompts: list of (id, messages, n). Returns {id: record}. A prompt without an answer is an error if required;
''', '''    """prompts: list of (id, messages, n) or (id, messages, n, {"think": tokens, "answer": tokens}). Returns {id: record}. A
    prompt without an answer is an error if required;
''')
    sub('''"".join(json.dumps({"id": i, "messages": m, "n": n}) + "\\n" for i, m, n in todo))''', '''"".join(json.dumps({"id": i, "messages": m, "n": n, **(limits[0] if limits else {})}) + "\\n"
                                  for i, m, n, *limits in todo))''')
if "longer" in PARTS:
    sub('''QWEN35_CODES = first_answers("qwen35", QWEN35)
''', '''QWEN35_CODES = first_answers("qwen35", QWEN35)
CUT = Counter()  # task id -> how many of the eight reasoning answers of steps 2 and 4 reached the limit
for name in ("qwen3", "qwen35"):
    for record in read_jsonl(OUTPUT_DIR / f"{name}_out.jsonl"):
        CUT[record["id"]] += sum(record["cut"])
''')
if {"direct7b", "names7b", "nocalls7b", "cpp7b", "types7b", "namescpp7b"} & set(PARTS) or any(x[1] == "7b" for x in MORE):  # a new kind of request for the worker without reasoning
    sub('''"answers": SamplingParams(n=2, temperature=0.6, top_p=0.95, max_tokens=400),''', '''"answers": SamplingParams(n=2, temperature=0.6, top_p=0.95, max_tokens=400),
                            "programs": SamplingParams(n=40, temperature=0.8, top_p=0.95, max_tokens=1000),''')
    sub('''batch = 64 if kind == "plain" else 512''', '''batch = 64 if kind in ("plain", "programs") else 512''')
    sub('''"answers": chat answers. "verdicts"''', '''"answers": chat answers. "programs": 40 of them. "verdicts"''')
# --- rivals: the results of the later programs
sub('''def rivals(row):
    """The other results of a task that count as rivals of the answer of step 6, most supported first, and the programs of
    every result."""
    tid, support, strong, programs, first = row["task_id"], Counter(), set(), {}, {}
''', '''MORE_CODES = {}  # programs written later for exact descriptions: source -> task id -> programs
MOST_RIVALS = 8  # for an exact description


def rivals(row):
    """The other results of a task that count as rivals of the answer of step 6, most supported first, and the programs of
    every result. A result that the earlier steps know keeps their programs."""
    tid, support, strong, programs, first = row["task_id"], Counter(), set(), {}, {}
''')
hand = '("7B plain", PLAIN_CODES[tid]), ("reasoning", HAND_CODES.get(tid, []))]\n' in s
a = s[s.index("    sources += [(f\"{name} plain\", codes[tid]) for name, codes in OTHER_PLAIN.items() if tid in codes]\n"):s.index("    answer = answer_key(FINAL[tid][1])\n    keys = [key for key")]
sub(a, '''    if tid in OWN_WORDING:
        sources += [(f"{name} plain", codes[tid]) for name, codes in OTHER_PLAIN.items() if tid in codes]
    later = [(name, codes[tid]) for name, codes in MORE_CODES.items() if codes.get(tid)]
    for group in (sources, later):
        known = set(programs)
        for source, codes in group:
            for code, outputs in zip(codes, run_codes(row, codes)):
                if outputs and not all_none(outputs):
                    key = answer_key(outputs)
                    first.setdefault(key, outputs)
                    if key not in known:
                        programs.setdefault(key, []).append(code)
            for key, share in shares(run_codes(row, codes)).items():
                support[key] += share
                if source.startswith("reasoning") or share >= 0.1:
                    strong.add(key)
''')
sub("if key in strong and key != answer][:6]", "if key in strong and key != answer][:6 if tid in OWN_WORDING else MOST_RIVALS]")
if "HAND_TWICE = {}" in s: sub('if source.startswith("reasoning") or share >= 0.1:', 'if source.startswith("reasoning") or share >= 0.1 or key in HAND_TWICE.get(tid, ()):')
REPORT = """Here is a Python function. Look only at its code; its name may be misleading.

{code}

Report what this function really does, in at most six short lines, for a reader who does not see the code:
- what each argument is used for, in their order; say so if an argument is not used or changes nothing;
- what exactly is computed, counted or collected, and which items take part or are left out;
- which special cases the code treats differently, and what it returns then;
- what is returned: type, nesting and order.
Report only what the code does. Do not guess what it was meant to do, and do not judge it."""
ALIGN = """{task}

Someone wrote a program for this description. Another person, who saw only the code, reports what it really does:

{report}

Check the description phrase by phrase against this report. The program may have left out a phrase, understood a phrase in another sense, mixed up the order or the meaning of the arguments, used a simpler rule than the one that a term of the description stands for, or added something that the description does not ask for. Name every such point. The program may also be right.
Then write the complete Python function `{entry}` that does exactly what the description says, in the most direct way.
Give the final code in one ```python block with the imports it needs and no tests or examples."""
# --- the new programs, between the first list of comparisons (and the results by hand) and the choice of the rules
MD = ["", "# %% [markdown]", "### More programs for the exact descriptions", "",
      "Where a program of the earlier steps misreads an exact description, usually all of them do, and more samples of the same prompt do not help. So the models write more programs for every exact description on which the programs disagree"
      + (" (or, for the last kind below, whose reasoning was cut)" if "longer" in PARTS else "") + ". These programs are no votes. Each new result is one more rival in the comparisons below. The text of the request is the same for every task."]
CODE = ['''DISPUTED = {key.split("|")[0]: pair["row"] for key, pair in PAIRS.items() if key.split("|")[0] not in OWN_WORDING}
''']
if {"direct", "direct7b"} & set(PARTS):
    who = "; ".join(w for p, w in (("direct", "Qwen3.5-9B, thinking, 4 answers"), ("direct7b", "Coder-7B, 40 answers")) if p in PARTS)
    MD.append(f"- **Phrase by phrase** ({who}): first settle what every phrase demands, then carry the demands out one after the other, without formulas or shortcuts."); CODE.append('DIRECT = """' + text_of("e292/make292.py") + '"""\n')
if "readings" in PARTS:
    MD.append("- **Several readings** (Qwen3.5-9B, thinking, 4 answers): the three most sensible readings that differ on at least one of the calls, with one program each."); CODE.append('READINGS = """' + text_of("e297/make297.py") + '"""\n')
if {"names", "names7b"} & set(PARTS):
    who = "; ".join(w for p, w in (("names", "Qwen3.5-9B, thinking, 4 answers"), ("names7b", "Coder-7B, 40 answers")) if p in PARTS)
    MD.append(f"- **Neutral names** ({who}): the names of a function and its parameters sometimes contradict the description, and models trust the names more. So Qwen3.5-9B writes the header once more with neutral names, and the programs are written for this header.")
if "nocalls7b" in PARTS: MD.append("- **Without the calls** (Coder-7B, 40 answers): the same request without the lines that show how the function is called. The look of the arguments can mislead as well.")
if "cpp7b" in PARTS: MD.append("- **By way of C++** (Coder-7B, 40 answers): first the function in C++, then its translation into Python, statement by statement. Only the Python part runs.")
if "types7b" in PARTS: MD.append("- **Types first** (Coder-7B, 40 answers): first the kind of value that every call passes at every position and the words of the description that speak of it, then what is returned, then the function with full type annotations.")
if "anchor7b" in PARTS: MD.append("- **The description counts more** (Coder-7B, 40 answers): at every token the model also reads the same request without the description. The difference between the two scores shows what the description changes, and it is enlarged (prompt anchoring). The weights stay the same.")
if "namescpp7b" in PARTS: MD.append("- **Neutral names and C++** (Coder-7B, 40 answers): the way over C++ once more, with a header in which Qwen3.5-9B has replaced the names of the function and its parameters by neutral ones.")
if "rules" in PARTS: MD.append("- **With the reading rules** (Qwen3.5-9B, thinking, 4 answers): the prompt of step 4 plus the rules that the model itself names most often when it compares the results of this task (at most three). Otherwise a rule could only help if some program had followed it by chance.")
if "reports" in PARTS: MD.append("- **After a report** (Qwen3.5-9B): the model first reports what a typical program of the current answer, and of the two strongest rivals, really does; it sees only the code. Then, thinking, it checks the description phrase by phrase against such a report and writes the function (up to 6 answers). A misreading that all programs share is easier to notice in words than in the code or in its results.")
if "longer" in PARTS: MD.append("- **More room to think** (Qwen3.5-9B, 4 answers): the prompt of step 4 again with up to 24,576 tokens of reasoning, for the exact descriptions for which at least half of the eight reasoning answers of steps 2 and 4 were cut.")
if "plain" in PARTS: MD.append("- **Plain completions** of Qwen3.5-9B and Qwen3-8B, as in step 8.")
CODE.append('''

def request(row, task):
    return [{"role": "user", "content": with_calls(row) + "\\n\\n" + task.format(entry=row["entry_point"])}]


def more_programs(source, answers, rows):
    """answers: {task id: list of answers}. Keeps the programs that define the function."""
    MORE_CODES[source] = {tid: [code for text in answers[tid] if (code := clean_code(text, row))] for tid, row in rows.items()}
    print(f"{source}: {sum(map(len, MORE_CODES[source].values()))} programs for {len(rows)} tasks")

''')
if {"names", "names7b", "namescpp7b"} & set(PARTS) and "NEUTRAL = {" not in s:
    v = (H / "var15.py").read_text(); b = v[v.index("RENAME = "):v.index("HIDDEN_PAIRS = {")].replace("\\\\", "\0").replace("\\n", "\n").replace('\\"', '"').replace("\0", "\\")
    ns = {}; body = v[v.index("s = s.replace(a, a + '''") + len("s = s.replace(a, a + "):]; body = eval(body[:body.index("''')") + 3]); body = body[:body.index("HIDDEN_PAIRS = {")].strip("\n") + "\n"
    CODE.append("\n" + body.replace('EXACT_ROWS = {key.split("|")[0]: pair["row"] for key, pair in PAIRS.items() if key.split("|")[0] not in OWN_WORDING}\n', "").replace("EXACT_ROWS", "DISPUTED"))
if "direct" in PARTS: CODE.append('''records = run_qwen("direct_think", QWEN35, [(tid, request(row, DIRECT), 4) for tid, row in DISPUTED.items()], 1024)
more_programs("reasoning, phrase by phrase", {tid: records[tid]["texts"] for tid in DISPUTED}, DISPUTED)
''')
if "readings" in PARTS: CODE.append('''records = run_qwen("readings_think", QWEN35, [(tid, request(row, READINGS), 4, {"answer": 2560}) for tid, row in DISPUTED.items()], 3072)
BLOCK = re.compile(r"\\x60{3}(?:python|py)?[ \\t]*\\n(.*?)(?:\\n\\x60{3}|\\Z)", re.DOTALL)
more_programs("reasoning, several readings", {tid: [f"\\x60\\x60\\x60python\\n{block}\\n\\x60\\x60\\x60" for text in records[tid]["texts"]
                                                   for block in [b for b in BLOCK.findall(text) if "def " in b][:4]] for tid in DISPUTED}, DISPUTED)
''')
NAMES_AGREED = any(x[0] == "names" and x[2] == "agreed" for x in MORE)
if {"names", "names7b", "namescpp7b"} & set(PARTS): CODE.append('''REAL_NAME = {row["task_id"]: row["entry_point"] for row in TEST}
''' * NAMES_AGREED + '''HIDDEN = {tid: row for tid, row in NEUTRAL.items() if row}


def real_name(tid, text):
    """The program under the function's real name again."""
    return re.sub(r"\\bsolve\\b", REAL_NAME[tid], clean_code(text, HIDDEN[tid]))

'''.replace("REAL_NAME[tid]", "REAL_NAME[tid]" if NAMES_AGREED else 'DISPUTED[tid]["entry_point"]'))
if "names" in PARTS: CODE.append('''records = run_qwen("names_think", QWEN35, [(tid, request(row, QWEN3_TASK), 4) for tid, row in HIDDEN.items()], 1024)
more_programs("reasoning, neutral names", {tid: [real_name(tid, text) for text in records[tid]["texts"]] for tid in HIDDEN}, {tid: DISPUTED[tid] for tid in HIDDEN})
''')
if "rules" in PARTS: CODE.append('''FIRST = run_compare("choose_first", "answers", {f"{key}|{order}": choose_prompt(pair, order) for key, pair in PAIRS.items()
                                                if key.split("|")[0] in DISPUTED for order in ORDERS2})
NAMED = {tid: Counter() for tid in DISPUTED}
for key in PAIRS:
    if key.split("|")[0] in DISPUTED:
        NAMED[key.split("|")[0]].update(chosen_rules(FIRST, key))
GUIDED = {tid: [i for i, _ in sorted(named.items(), key=lambda item: (-item[1], item[0]))][:3] for tid, named in NAMED.items() if named}


def guided_request(row, rules):
    return [{"role": "user", "content": with_calls(row) + "\\n\\nHow such phrases are meant in this collection of tasks, each with an example from another task:\\n"
                                        + "\\n".join(f"- {RULES[i][1]} Example: {RULES[i][2]}" for i in rules)
                                        + "\\n\\n" + QWEN3_TASK.format(entry=row["entry_point"])}]


records = run_qwen("guided_think", QWEN35, [(tid, guided_request(DISPUTED[tid], rules), 4) for tid, rules in GUIDED.items()], 2048)
more_programs("reasoning, with rules", {tid: records[tid]["texts"] for tid in GUIDED}, {tid: DISPUTED[tid] for tid in GUIDED})
''')
if "reports" in PARTS:
    a = s[s.index("def bare_code(code):"):s.index("def reverse_examples(row, count=6):")]; sub(a, "")  # needed earlier now: moved from step 10
    CODE.append('REPORT = """' + REPORT + '"""\nALIGN = """' + ALIGN + '"""\n\n\n' + a.strip("\n") + '''


REPORTED = {}  # "task|result" -> the most frequent program of the answer of step 6 and of the two strongest rivals
for key, pair in PAIRS.items():
    tid, number = key.split("|")
    if tid in DISPUTED and int(number) < 2:
        for name, codes in ((f"{tid}|answer", pair["codes"]["old"]), (key, pair["codes"]["new"])):
            for code in typical_programs(codes, 1):
                REPORTED.setdefault(name, code)
REPORTS = run_compare("describe", "answers", {name: [{"role": "user", "content": REPORT.format(code=fenced(code))}]
                                              for name, code in REPORTED.items()})
records = run_qwen("align_think", QWEN35, [(f"{name}|{n}", [{"role": "user", "content": ALIGN.format(
    task=with_calls(DISPUTED[name.split("|")[0]]), report=text.strip(), entry=DISPUTED[name.split("|")[0]]["entry_point"])}], 1)
    for name in REPORTED for n, text in enumerate(REPORTS[name]["texts"])], 2048)
AFTER_REPORT = {tid: [records[i]["texts"][0] for i in records if i.split("|")[0] == tid] for tid in DISPUTED}
more_programs("reasoning, after a report", AFTER_REPORT, DISPUTED)
''')
if "direct7b" in PARTS: CODE.append('''records = run_compare("direct_coder", "programs", {tid: request(row, DIRECT) for tid, row in DISPUTED.items()}, CODER_VLLM)
more_programs("7B, phrase by phrase", {tid: records[tid]["texts"] for tid in DISPUTED}, DISPUTED)
''')
if "names7b" in PARTS: CODE.append('''records = run_compare("names_coder", "programs", {tid: request(row, QWEN3_TASK) for tid, row in HIDDEN.items()}, CODER_VLLM)
more_programs("7B, neutral names", {tid: [real_name(tid, text) for text in records[tid]["texts"]] for tid in HIDDEN}, {tid: DISPUTED[tid] for tid in HIDDEN})
''')
if "nocalls7b" in PARTS: CODE.append('''records = run_compare("nocalls_coder", "programs", {tid: [{"role": "user", "content": row["prompt"].rstrip("\\n") + "\\n\\n"
                                                               + QWEN3_TASK.format(entry=row["entry_point"])}] for tid, row in DISPUTED.items()}, CODER_VLLM)
more_programs("7B, without the calls", {tid: records[tid]["texts"] for tid in DISPUTED}, DISPUTED)
''')
if "cpp7b" in PARTS: CODE.append('CPP = """' + text_of("e324/make324.py", "CPP") + '"""\n' + '''records = run_compare("cpp_coder", "programs", {tid: request(row, CPP) for tid, row in DISPUTED.items()}, CODER_VLLM)
FENCE = "\x60" * 3 + "python"
more_programs("7B, by way of C++", {tid: [text[text.rfind(FENCE):] for text in records[tid]["texts"] if FENCE in text] for tid in DISPUTED}, DISPUTED)
''')
if "types7b" in PARTS: CODE.append('TYPES = """' + text_of("e328/make328.py", "TYPES") + '"""\n' + '''records = run_compare("types_coder", "programs", {tid: request(row, TYPES) for tid, row in DISPUTED.items()}, CODER_VLLM)
more_programs("7B, types first", {tid: records[tid]["texts"] for tid in DISPUTED}, DISPUTED)
''')
if "namescpp7b" in PARTS: CODE.append(('' if "cpp7b" in PARTS else 'CPP = """' + text_of("e324/make324.py", "CPP") + '"""\nFENCE = "\x60" * 3 + "python"\n') + '''records = run_compare("namescpp_coder", "programs", {tid: request(row, CPP) for tid, row in HIDDEN.items()}, CODER_VLLM)
more_programs("7B, neutral names and C++", {tid: [real_name(tid, text[text.rfind(FENCE):]) for text in records[tid]["texts"] if FENCE in text]
                                            for tid in HIDDEN}, {tid: DISPUTED[tid] for tid in HIDDEN})
''')
if "anchor7b" in PARTS: CODE.append("ANCHOR_WORKER = r\'\'\'\n" + anchor_worker() + "\'\'\'\n" + '''(OUTPUT_DIR / "anchor_worker.py").write_text(ANCHOR_WORKER)
ANCHOR = ''' + (H.parent / "e329/strength.txt").read_text().strip() + '''  # how much the difference between the prompts with and without the description counts (1 = usual sampling); chosen on train and dev


def run_anchored(name, prompts):
    """prompts: {id: (messages, messages without the description)}. 40 programs each. Returns {id: record}."""
    source, target = OUTPUT_DIR / f"{name}_in.jsonl", OUTPUT_DIR / f"{name}_out.jsonl"
    done = {record["id"] for record in read_jsonl(target)} if target.exists() else set()
    todo = {i: pair for i, pair in prompts.items() if i not in done}
    print(f"{name}: {len(todo)} of {len(prompts)} prompts to run")
    if todo:
        source.write_text("".join(json.dumps({"id": i, "full": full, "bare": bare}) + "\\n" for i, (full, bare) in todo.items()))
        with (OUTPUT_DIR / f"{name}.log").open("w") as log:
            subprocess.run([VLLM_PYTHON, str(OUTPUT_DIR / "anchor_worker.py"), str(source), str(target), str(ANCHOR), *CODER_VLLM],
                           check=True, stdout=log, stderr=subprocess.STDOUT)
    return {record["id"]: record for record in read_jsonl(target)}


def without_description(messages):
    """The same request, starting with the line that announces the header."""
    text = messages[0]["content"]
    return [{"role": "user", "content": text[text.index("Implement this Python function:"):]}]


records = run_anchored("anchor_coder", {tid: (request(row, QWEN3_TASK), without_description(request(row, QWEN3_TASK))) for tid, row in DISPUTED.items()})
more_programs("7B, the description counts more", {tid: records[tid]["texts"] for tid in DISPUTED}, DISPUTED)
''')
if "longer" in PARTS: CODE.append('''LONGER = {row["task_id"]: row for row in TEST if row["task_id"] not in OWN_WORDING and CUT[row["task_id"]] >= 4}
records = run_qwen("longer_think", QWEN35, [(tid, chat_qwen(row), 4, {"think": 24576}) for tid, row in LONGER.items()], 20480)
more_programs("reasoning, longer", {tid: records[tid]["texts"] for tid in LONGER}, LONGER)
''')
if "plain" in PARTS: CODE.append('''for name, model in (("qwen35", QWEN35), ("qwen3", QWEN3)):
    MORE_CODES[f"{name}, plain"] = plain_codes(f"plain_exact_{name}", model, list(DISPUTED.values()))
''')
if MORE:
    WHO = {"q35": "Qwen3.5-9B", "q3": "Qwen3-8B", "7b": "Coder-7B"}; WHAT = {"names": "with neutral names", "direct": "phrase by phrase", "rules": "with the reading rules", "both": "phrase by phrase with the reading rules", "reports": "after a report"}
    MD.append("- **The same requests again**: " + "; ".join(f"{WHAT[a]}, {WHO[b]}, {n} answers" + (" for the exact descriptions on which all programs agree" if c == "agreed" else "") for a, b, c, n in MORE) + ".")
    if any(x[0] == "both" for x in MORE): CODE.append('''

def guided_direct(row, rules):
    return [{"role": "user", "content": guided_request(row, rules)[0]["content"].replace(QWEN3_TASK.format(entry=row["entry_point"]),
                                                                                         DIRECT.format(entry=row["entry_point"]))}]

''')
    if any(x[2] == "agreed" for x in MORE): CODE.append('''AGREED = {row["task_id"]: row for row in TEST if row["task_id"] not in OWN_WORDING and row["task_id"] not in DISPUTED}
''')
    for a, b, c, n in MORE:
        m, name, rows = {"q35": "QWEN35", "q3": "QWEN3", "7b": "CODER_VLLM"}[b], f"{a}_{b}_{c}{n}_think", {"exact": "DISPUTED", "agreed": "AGREED"}[c]
        if a == "names":
            who = WHO[b]; at = "AGREED" if c == "agreed" else "DISPUTED"; name = f"names_{b}_{c}{n}" + ("_coder" if b == "7b" else "_think")
            if c == "agreed" and not any("AGREED_NAMES = " in x for x in CODE): CODE.append('''AGREED_NAMES = run_compare("choose_names_agreed", "answers", {tid: [{"role": "user", "content": with_calls(row) + "\\n\\n" + RENAME}] for tid, row in AGREED.items()})
HIDDEN.update({tid: new for tid, row in AGREED.items() if (new := neutral_row(row, AGREED_NAMES[tid]["texts"]))})
''')
            ask = f'run_compare("{name}", "programs", {{tid: request(HIDDEN[tid], QWEN3_TASK) for tid in ROWS}}, CODER_VLLM)' if b == "7b" else f'run_qwen("{name}", {m}, [(tid, request(HIDDEN[tid], QWEN3_TASK), {n}) for tid in ROWS], 2048)'
            CODE.append(f'''ROWS = {{tid: row for tid, row in {at}.items() if tid in HIDDEN}}
records = {ask}
more_programs("{"7B, neutral names" if b == "7b" else "reasoning, neutral names, " + who}{", all agree" if c == "agreed" else ""}", {{tid: [real_name(tid, text) for text in records[tid]["texts"]] for tid in ROWS}}, ROWS)
'''); continue
        if a == "reports": CODE.append(f'''records = run_qwen("{name}", {m}, [(f"{{name}}|{{number}}", [{{"role": "user", "content": ALIGN.format(
    task=with_calls(DISPUTED[name.split("|")[0]]), report=text.strip(), entry=DISPUTED[name.split("|")[0]]["entry_point"])}}], {n})
    for name in REPORTED for number, text in enumerate(REPORTS[name]["texts"])], 2048)
more_programs("reasoning, {WHAT[a]}, {WHO[b]}", {{tid: [text for i in records if i.split("|")[0] == tid for text in records[i]["texts"]] for tid in DISPUTED}}, DISPUTED)
'''); continue
        ask, part = {"direct": ("request(row, DIRECT)", rows), "rules": ("guided_request(row, GUIDED[tid])", "GUIDED"), "both": ("guided_direct(row, GUIDED[tid])", "GUIDED")}[a]
        rows = f"{{tid: DISPUTED[tid] for tid in GUIDED}}" if part == "GUIDED" else rows
        CODE.append(f'''ROWS = {rows}
records = run_qwen("{name}", {m}, [(tid, {ask}, {n}) for tid, row in ROWS.items()], 2048)
more_programs("reasoning, {WHAT[a]}, {WHO[b]}{", all agree" if c == "agreed" else ""}", {{tid: records[tid]["texts"] for tid in ROWS}}, ROWS)
''')
every = ["**DISPUTED"] + ["**LONGER"] * ("longer" in PARTS) + ["**AGREED"] * any(x[2] == "agreed" for x in MORE)
CODE.append((f'''for tid, row in {{{", ".join(every)}}}.items():''' if len(every) > 1 else '''for tid, row in DISPUTED.items():''') + '''  # the comparisons of these tasks once more, now with the new results
    PAIRS = {key: pair for key, pair in PAIRS.items() if key.split("|")[0] != tid}
    PAIRS.update(comparable(rival_pairs(row)))
print(f"{len(PAIRS)} comparisons with the results of the new programs")
''')
a = '''CHOICES = run_compare("choose", "answers", {f"{key}|{order}": choose_prompt(pair, order)
'''
sub(a, "\n".join(MD) + "\n\n# %%\n" + "".join(CODE) + "\n# %%\n" + a)
if any(x[2] == "agreed" for x in MORE):
    sub('''def possible(key):
    """A rival of a short description needs the support of every kind of evidence."""
    return key.split("|")[0] not in OWN_WORDING or min(SIGNALS[key]) > 0
''', '''def possible(key):
    """A rival of a short description needs the support of every kind of evidence. So does a rival of an exact description on which
    all programs of steps 1 to 8 agree, except for the plain completions, because they are among these programs."""
    if key.split("|")[0] in AGREED:
        return min(SIGNALS[key][:1] + SIGNALS[key][2:]) > 0
    return key.split("|")[0] not in OWN_WORDING or min(SIGNALS[key]) > 0
''')
# --- the saved answers of the new requests
new = [f"{n}_out.jsonl" for p, n in (("direct", "direct_think"), ("direct7b", "direct_coder"), ("readings", "readings_think"), ("names", "names_think"), ("names7b", "names_coder"), ("nocalls7b", "nocalls_coder"), ("cpp7b", "cpp_coder"), ("types7b", "types_coder"), ("namescpp7b", "namescpp_coder"), ("anchor7b", "anchor_coder"), ("longer", "longer_think"), ("rules", "choose_first"), ("rules", "guided_think"), ("reports", "describe"), ("reports", "align_think")) if p in PARTS] + ["plain_exact_qwen35_out.jsonl", "plain_exact_qwen3_out.jsonl"] * ("plain" in PARTS) + [f"{a}_{b}_{c}{n}_{'coder' if b == '7b' else 'think'}_out.jsonl" for a, b, c, n in MORE] + ["choose_names_agreed_out.jsonl"] * any(x[0] == "names" and x[2] == "agreed" for x in MORE)
if {"names", "names7b", "namescpp7b"} & set(PARTS) and '"choose_names_out.jsonl"' not in s: new.append("choose_names_out.jsonl")
sub('"think_out.jsonl", "wording_out.json"]', '"think_out.jsonl", "wording_out.json",\n                    ' + ", ".join(f'"{n}"' for n in new) + "]"); OUT.write_text(s); print(len(s), "characters; parts:", " ".join(PARTS), "| results by hand in the source:", hand)
