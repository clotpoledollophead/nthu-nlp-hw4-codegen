# %% [markdown]
## 10. Step 7: which descriptions keep the collection's own wording?

The train and dev descriptions are short sentences such as "Write a function to find the gcd of the given array elements." Many test descriptions have this wording too, but others were rewritten into one exact sentence that also says how the result looks. The two kinds need different evidence. A short description leaves conventions open (which item comes first, one string or a list), and there it helps to know how the authors of the collection usually write such functions. An exact description has to be read closely.

Coder-7B tells the two kinds apart, without a list of tasks and without looking at any answer. It reads 45 random train and dev descriptions as a list and gives the log-probability of the description as the next item; then it does the same after 45 random test descriptions. The score is the difference per token, averaged over six lists of each kind. A description never follows a list that contains it. The border is fixed by the train and dev descriptions themselves: 90% of them have to count as own wording.

# %%
WORDING_WORKER = r'''
# Generative AI usage: written with help from Claude (Anthropic).
import json, random, sys

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, DynamicCache

LISTS, LIST_SIZE, BATCH = 6, 45, 16


def main():
    source, target, name, revision = sys.argv[1:]
    groups = json.load(open(source))  # {"own": {task_id: description}, "test": {task_id: description}}
    everything = {**groups["own"], **groups["test"]}
    tokenizer = AutoTokenizer.from_pretrained(name, revision=revision)
    model = AutoModelForCausalLM.from_pretrained(name, revision=revision, dtype=torch.bfloat16).to("cuda").eval()
    logs = {task_id: {"own": [], "test": []} for task_id in everything}
    for group, pool in groups.items():
        for number in range(LISTS):
            listed = random.Random(f"{group}{number}").sample(sorted(pool), LIST_SIZE)
            head = tokenizer.encode("Task descriptions of one collection:\n"
                                    + "".join(f"- {pool[task_id]}\n" for task_id in listed) + "-",
                                    add_special_tokens=False)
            items = [(task_id, tokenizer.encode(f" {text}\n", add_special_tokens=False))
                     for task_id, text in everything.items() if task_id not in listed]
            items.sort(key=lambda item: len(item[1]))
            with torch.inference_mode():
                past = model(input_ids=torch.tensor([head], device="cuda"), use_cache=True, logits_to_keep=1)
                first = past.logits[0, -1].float().log_softmax(-1).cpu()
                layers = [(layer.keys, layer.values) for layer in past.past_key_values.layers]
                for start in range(0, len(items), BATCH):  # all items of a batch continue the same list
                    batch = items[start:start + BATCH]
                    longest = max(len(ids) for _, ids in batch)
                    cache = DynamicCache()
                    for index, (keys, values) in enumerate(layers):
                        cache.update(keys.expand(len(batch), -1, -1, -1), values.expand(len(batch), -1, -1, -1), index)
                    ids = torch.tensor([x + [x[-1]] * (longest - len(x)) for _, x in batch], device="cuda")
                    mask = torch.ones(len(batch), len(head) + longest, dtype=torch.long, device="cuda")
                    logits = model(input_ids=ids, attention_mask=mask, past_key_values=cache, use_cache=True).logits
                    later = logits[:, :-1].float().log_softmax(-1).gather(-1, ids[:, 1:, None])[..., 0].cpu()
                    for row, (task_id, x) in enumerate(batch):
                        total = first[x[0]].item() + later[row, :len(x) - 1].sum().item()
                        logs[task_id][group].append(total / len(x))
    json.dump(logs, open(target, "w"))


if __name__ == "__main__":
    main()
'''
(OUTPUT_DIR / "wording_worker.py").write_text(WORDING_WORKER)


def description(row):
    text = " ".join(row["prompt"].split("\n\nImplement")[0].split())
    return re.sub(r"\s*https?://\S+|\s*geeksforgeeks\S+", "", text)


CODER_REVISION = "c03e6d358207e414f1eca0bb1891e29f1db0e242"
CODER_VLLM = (CODER, CODER_REVISION)
wording_path = OUTPUT_DIR / "wording_out.json"
if not wording_path.exists():
    source = OUTPUT_DIR / "wording_in.json"
    source.write_text(json.dumps({"own": {row["task_id"]: description(row) for row in TRAIN + DEV},
                                  "test": {row["task_id"]: description(row) for row in TEST}}))
    with (OUTPUT_DIR / "wording.log").open("w") as log:
        subprocess.run([VLLM_PYTHON, str(OUTPUT_DIR / "wording_worker.py"), str(source), str(wording_path),
                        *CODER_VLLM], check=True, stdout=log, stderr=subprocess.STDOUT)
WORDING = {task_id: sum(logs["own"]) / len(logs["own"]) - sum(logs["test"]) / len(logs["test"])
           for task_id, logs in json.loads(wording_path.read_text()).items() if logs["own"] and logs["test"]}
labelled_scores = sorted(WORDING[row["task_id"]] for row in TRAIN + DEV if row["task_id"] in WORDING)
BORDER = labelled_scores[len(labelled_scores) // 10]
OWN_WORDING = {row["task_id"] for row in TEST if WORDING[row["task_id"]] >= BORDER}
print(f"Own wording: {len(OWN_WORDING)} of {len(TEST)} test descriptions (border {BORDER:+.3f})")

# %% [markdown]
## 11. Step 8: more evidence for the tasks in the collection's own wording

On about 40% of the tasks the programs of steps 1 to 4 return different results, and the fixed vote weights decide. For the tasks in the collection's own wording the same three models give two more kinds of evidence, and the train and dev tasks, which have this wording too, show how much each kind is worth.

1. **Plain completions.** Coder-7B continues an ordinary Python file: eight similar solved tasks (task, function, calls, the author's own code), then the header of the new task. No chat, no instructions. Such a continuation shows the habits of the people who wrote this data set, while the reasoning models follow the literal text. 40 samples per task.
2. **Solved picks.** On the train and dev tasks the programs disagree as well, and there the right result is known. Every model reads all these solved cases (description, results of the different programs, the right option), the four most similar ones again, and then one more item. We read the probability of every option letter, averaged over eight orders of the options. No reasoning text is generated.

Both use the same text for every task. The next cell lets the three models answer the train tasks with the prompts of steps 1, 2 and 4.

# %%
QUICK_WORKER = r'''
# Generative AI usage: written with help from Claude (Anthropic).
import json, math, sys
from collections import Counter
from pathlib import Path


def main():
    source, target, kind, max_context, hub, revision = sys.argv[1:]
    done = {json.loads(line)["id"] for line in open(target)} if Path(target).exists() else set()
    rows = [row for row in map(json.loads, open(source)) if row["id"] not in done]
    if not rows:
        return
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt
    text_only = {"limit_mm_per_prompt": {"image": 0, "video": 0}} if "Qwen3.5" in hub else {}
    llm = LLM(model=hub, revision=revision, tokenizer_revision=revision, dtype="bfloat16",
              quantization=None if "Coder" in hub else "fp8", gpu_memory_utilization=0.90, enable_prefix_caching=True,
              seed=2026, max_model_len=int(max_context), max_logprobs=30, **text_only)
    tokenizer = llm.get_tokenizer()
    if kind == "letters":
        sampling = SamplingParams(max_tokens=1, temperature=1.0, logprobs=30)
    else:  # "chat": 20 chat answers, "plain": 40 continuations of a Python file
        stop = ["\n# Task:", "\nprint(", "\nassert ", "\nif __name__"] if kind == "plain" else None
        sampling = SamplingParams(n=20 if kind == "chat" else 40, temperature=0.8, top_p=0.95, max_tokens=512, stop=stop)
    with open(target, "a") as file:
        size = 128 if kind == "letters" else 64
        for start in range(0, len(rows), size):
            chunk = rows[start:start + size]
            if kind == "chat":
                ids = [tokenizer.apply_chat_template(row["prompt"], tokenize=True, add_generation_prompt=True)
                       for row in chunk]
                ids = [list(x["input_ids"]) if hasattr(x, "keys") else list(x) for x in ids]
            else:
                ids = [tokenizer.encode(row["prompt"], add_special_tokens=False) for row in chunk]
            for row, result in zip(chunk, llm.generate([TokensPrompt(prompt_token_ids=x) for x in ids], sampling,
                                                       use_tqdm=False)):
                if kind == "letters":
                    record = Counter()
                    for token in result.outputs[0].logprobs[0].values():
                        letter = (token.decoded_token or "").strip()
                        if letter in tuple("ABCDEF"):
                            record[letter] += math.exp(token.logprob)
                    record = {"p": dict(record)}
                else:
                    record = {"texts": [sample.text for sample in result.outputs]}
                file.write(json.dumps({"id": row["id"], **record}) + "\n")
            file.flush()


if __name__ == "__main__":
    main()
'''
(OUTPUT_DIR / "quick_worker.py").write_text(QUICK_WORKER)


def run_quick(name, kind, model, prompts, context):
    """prompts: {id: chat messages or text}. One process on one GPU. Returns {id: record}."""
    target = OUTPUT_DIR / f"{name}_out.jsonl"
    done = {record["id"] for record in read_jsonl(target)} if target.exists() else set()
    todo = {i: prompt for i, prompt in prompts.items() if i not in done}
    print(f"{name}: {len(todo)} of {len(prompts)} prompts to run")
    if todo:
        source = OUTPUT_DIR / f"{name}_in.jsonl"
        source.write_text("".join(json.dumps({"id": i, "prompt": prompt}) + "\n" for i, prompt in todo.items()))
        with (OUTPUT_DIR / f"{name}.log").open("w") as log:
            subprocess.run([VLLM_PYTHON, str(OUTPUT_DIR / "quick_worker.py"), str(source), str(target), kind,
                            str(context), *model], check=True, stdout=log, stderr=subprocess.STDOUT)
    records = {record["id"]: record for record in read_jsonl(target)}
    assert all(i in records for i in prompts), f"{name}: answers are missing"
    return records


train_coder = run_quick("coder_train", "chat", CODER_VLLM, {row["task_id"]: chat_coder(row) for row in TRAIN}, 6144)
train_qwen = {name: run_qwen(f"{name}_train", model, [(row["task_id"], chat_qwen(row), 4) for row in TRAIN], 2048)
              for name, model in (("qwen3", QWEN3), ("qwen35", QWEN35))}


def cleaned(records, row):
    return [clean_code(text, row) for text in records[row["task_id"]]["texts"]]


# The programs of every task by source. A train task has 20 chat programs of Coder-7B instead of 40, so each counts
# twice, and its Qwen3-8B programs are not repaired.
SOURCES = {row["task_id"]: {"coder": CODER_CODES[row["task_id"]], "qwen3": QWEN3_CODES[row["task_id"]],
                            "qwen3_first": QWEN3_FIRST[row["task_id"]], "qwen35": QWEN35_CODES[row["task_id"]]}
           for row in TASKS}
for row in TRAIN:
    first = cleaned(train_qwen["qwen3"], row)
    SOURCES[row["task_id"]] = {"coder": cleaned(train_coder, row) * 2, "qwen3": first, "qwen3_first": first,
                               "qwen35": cleaned(train_qwen["qwen35"], row)}

# %% [markdown]
The options of a task are its at most six best supported results (7B programs count 1, reasoning programs 10, at least 2 in total). A task is disputed if it has two or more. The disputed train and dev tasks whose right result is among the options become the solved picks.

# %%
def as_floats(value):
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return float(value) if abs(value) < 1e300 else str(value)[:60]
    if isinstance(value, list):
        return [as_floats(item) for item in value]
    return {key: as_floats(item) for key, item in value.items()} if isinstance(value, dict) else value


def answer_key(outputs):
    """Like output_key, but 1 and 1.0 are the same number."""
    return json.dumps(as_floats(outputs), sort_keys=True)


def shares(outputs, total=None):
    """Result -> share of the programs that return it. Programs without a result count in the total."""
    counts = Counter(answer_key(o) for o in outputs if o and not all_none(o))
    return {key: count / (total or max(len(outputs), 1)) for key, count in counts.items()}


def task_options(row):
    support, first = Counter(), {}
    for source, weight in (("coder", 1), ("qwen3", 10), ("qwen3_first", 10), ("qwen35", 10)):
        for outputs in run_codes(row, SOURCES[row["task_id"]][source]):
            if outputs and not all_none(outputs):
                support[answer_key(outputs)] += weight
                first.setdefault(answer_key(outputs), outputs)
    return [first[key] for key, count in support.most_common(6) if count >= 2]


OPTIONS = {row["task_id"]: options for row in TRAIN + TASKS if len(options := task_options(row)) >= 2}
REFERENCE = {row["task_id"]: answer_key(collect_outputs(row, row["code"])) for row in TRAIN + DEV
             if row["task_id"] in OPTIONS}
SOLVED = {tid for tid, key in REFERENCE.items() if key in map(answer_key, OPTIONS[tid])}
DISPUTED = [row for row in TEST if row["task_id"] in OPTIONS and row["task_id"] in OWN_WORDING]
print(f"Own wording and disputed: {len(DISPUTED)} test tasks; solved picks from train and dev: {len(SOLVED)}")

# %% [markdown]
**The two prompts.** The choice prompt shows the three calls on which the options differ most.

# %%
def call_texts(row):
    return [row["entry_point"] + (source[:-2] + ")" if source.endswith(",)") else source) for source in row["inputs"]]


def shown(value, limit=130):
    text = repr(value) if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    return text if len(text) <= limit else text[:limit * 2 // 3] + " ... " + text[-limit // 3:]


def pick_item(row, options):
    """Description, function header and what every option returns, ending in "Answer:"."""
    calls = call_texts(row)
    by_difference = sorted(range(len(calls)), key=lambda i: (-len({answer_key([o[i]]) for o in options}), i))
    lines = [f"Description: {description(row)}", f"def {row['prompt'].split('def ')[-1].split(':')[0].strip()}:"]
    for letter, outputs in zip("ABCDEF", options):
        lines += [f"Option {letter}:"] + [f"  {shorten(calls[i], 110)} -> {shown(outputs[i])}"
                                          for i in sorted(by_difference[:3])]
    return "\n".join(lines) + "\nAnswer:"


def solved_items(tids, start):
    """Solved picks with their right letter: the right result and at most three others in a random order."""
    items = []
    for number, tid in enumerate(tids, start):
        options = [json.loads(output_key(o)) for o in OPTIONS[tid]]  # dictionaries with sorted keys
        right = next(o for o in options if answer_key(o) == REFERENCE[tid])
        options = [right] + [o for o in options if answer_key(o) != REFERENCE[tid]][:3]
        random.Random(f"231{tid}").shuffle(options)
        letter = "ABCD"[[answer_key(o) for o in options].index(REFERENCE[tid])]
        items.append(f"### Item {number}\n{pick_item(LABELLED[tid], options)} {letter}")
    return "\n\n".join(items)


LABELLED = {row["task_id"]: row for row in EXAMPLES}
PICK_INTRO = ("Every item below gives the one-sentence description of a Python function from the same collection and the "
              "results that different programs for it returned. Exactly one option shows what the author of the "
              "description wants.\n\n")
by_number = sorted(SOLVED, key=lambda tid: int(tid.split("/")[1]))
ALL_PICKS = PICK_INTRO + solved_items(random.Random(7).sample(by_number, len(by_number)), 1) + "\n\n"
ORDERS = {}
for row in DISPUTED:
    for k in range(8):
        order = list(range(len(OPTIONS[row["task_id"]])))
        random.Random(f"{row['task_id']}{k}").shuffle(order)
        ORDERS[f"{row['task_id']}|{k}"] = order


def pick_prompts(row):
    """The prompt of one disputed task for each order of its options."""
    tid = row["task_id"]
    near = [e["task_id"] for e in similar_examples(row, len(EXAMPLES)) if e["task_id"] in SOLVED][:4][::-1]
    start = ALL_PICKS + solved_items(near, len(SOLVED) + 1) + f"\n\n### Item {len(SOLVED) + len(near) + 1}\n"
    return {f"{tid}|{k}": start + pick_item(row, [OPTIONS[tid][i] for i in ORDERS[f"{tid}|{k}"]]) for k in range(8)}


def file_header(row):
    signature = row["prompt"].split("def ")[-1].split("\n")[0].strip().rstrip(":").strip()
    calls = "".join(f"# Call: {shorten(call, 150)}\n" for call in call_texts(row)[:4])
    return f"# Task: {description(row)}\n# Function: {signature}\n{calls}"


def plain_prompt(row, k=8):
    """A Python file with k similar solved tasks (the most similar one last) that ends after the new task's header."""
    solved = [(e, e["code"].replace("\r\n", "\n").strip("\n")) for e in similar_examples(row, 40)]
    parts = [file_header(e) + code + "\n" for e, code in solved if len(code) < 1200][:k]
    return ("# Python functions of one collection. Every function does exactly what its task says.\n\n"
            + "\n\n".join(parts[::-1]) + "\n\n" + file_header(row))

# %% [markdown]
**Missing imports.** In a plain continuation the imports often stay at the top of the imagined file, so about 3% of the programs use `math` or `re` without importing it. For every such program the missing standard-library import is added; nothing else changes.

# %%
STANDARD_MODULES = set("math re sys os heapq itertools collections functools operator string random datetime bisect copy "
                       "statistics cmath json time fractions decimal calendar textwrap typing".split())
STANDARD_NAMES = {name: module for module, names in {
    "collections": "Counter defaultdict OrderedDict deque namedtuple ChainMap",
    "functools": "reduce lru_cache partial cmp_to_key",
    "itertools": "groupby combinations permutations product chain islice accumulate zip_longest cycle repeat "
                 "combinations_with_replacement takewhile dropwhile starmap tee count compress filterfalse",
    "math": "sqrt pi gcd ceil floor factorial log log2 log10 sin cos tan atan atan2 asin acos radians degrees hypot exp "
            "fabs isqrt inf comb perm prod",
    "operator": "itemgetter attrgetter mul add sub",
    "heapq": "heappush heappop heapify nlargest nsmallest heapreplace heappushpop merge",
    "bisect": "bisect_left bisect_right insort insort_left",
    "string": "ascii_lowercase ascii_uppercase ascii_letters digits punctuation", "copy": "deepcopy",
    "statistics": "mean median mode stdev variance", "datetime": "timedelta date", "fractions": "Fraction",
    "typing": "List Tuple Dict Set Any Optional Union Iterable Sequence Callable", "decimal": "Decimal",
    "sys": "maxsize"}.items() for name in names.split()}


def add_imports(code):
    try:
        nodes = list(ast.walk(ast.parse(code)))
    except (SyntaxError, ValueError):
        return code
    used, defined, attributes = set(), set(dir(builtins)), {}
    for node in nodes:
        if isinstance(node, ast.Name):
            (used if isinstance(node.ctx, ast.Load) else defined).add(node.id)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            defined.add(node.name)
        elif isinstance(node, ast.arg):
            defined.add(node.arg)
        elif isinstance(node, ast.ExceptHandler) and node.name:
            defined.add(node.name)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            if any(alias.name == "*" for alias in node.names):
                return code
            defined |= {(alias.asname or alias.name).split(".")[0] for alias in node.names}
        elif isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            attributes.setdefault(node.value.id, set()).add(node.attr)
    lines = []
    for name in sorted(used - defined):
        if name == "datetime" and attributes.get(name, set()) & {"strptime", "now", "today", "fromtimestamp"}:
            lines.append("from datetime import datetime")
        elif name == "bisect" and name not in attributes:
            lines.append("from bisect import bisect")
        elif name in STANDARD_MODULES:
            lines.append(f"import {name}")
        elif name in STANDARD_NAMES:
            lines.append(f"from {STANDARD_NAMES[name]} import {name}")
    return "\n".join(lines + [code])


PLAIN = run_quick("plain", "plain", CODER_VLLM, {row["task_id"]: plain_prompt(row) for row in TEST}, 8192)
pick_questions = {key: prompt for row in DISPUTED for key, prompt in pick_prompts(row).items()}
LETTERS = {name: run_quick(f"picks_{name}", "letters", model, pick_questions, 24576)
           for name, model in (("qwen35", QWEN35), ("qwen3", QWEN3), ("coder", CODER_VLLM))}

# %% [markdown]
## 12. Step 9: vote with learned weights on the tasks in the collection's own wording

Every option of a disputed task gets a score: the weighted sum of the square roots of its shares in the four kinds of chat programs and in the plain completions, plus a weighted letter term. The option with the highest score is the answer. All other tasks keep the answer of step 6 for now.

The six weights are those of a conditional logit model (the probability of an option is the softmax of its score), fitted by penalized maximum likelihood on the train and dev tasks, where the right result is known. Section 4 of the report gives the details and the accuracy on tasks left out of the fit.

# %%
WEIGHTS = [1.05, 0.72, 0.63, 0.43, 1.86, 0.86]  # Coder-7B, Qwen3-8B, before self-repair, Qwen3.5-9B, plain, letters


def letter_scores(row):
    """Per option: log of its mean letter probability, averaged over the models, below the best option, at least -5."""
    tid = row["task_id"]
    options = [answer_key(o) for o in OPTIONS[tid]]
    logs = Counter()
    for records in LETTERS.values():
        mean = Counter()
        for k in range(8):
            order, found = ORDERS[f"{tid}|{k}"], records[f"{tid}|{k}"]["p"]
            found = {letter: p for letter, p in found.items() if "ABCDEF".index(letter) < len(order)}
            for letter, p in found.items():
                mean[options[order["ABCDEF".index(letter)]]] += p / sum(found.values()) / 8
        for key in options:
            logs[key] += math.log(max(mean[key], 1e-3)) / len(LETTERS)
    return [max(logs[key] - max(logs.values()), -5.0) for key in options]


ANSWERS, changed = {row["task_id"]: FINAL[row["task_id"]][1] for row in TEST}, []
for row in DISPUTED:
    tid = row["task_id"]
    plain_codes = [add_imports(re.split(r"\n(?:# (?:Task|Function|Call):|```)", text)[0].strip("\n"))
                   for text in PLAIN[tid]["texts"]]
    programs = SOURCES[tid]
    columns = [shares(run_codes(row, programs["coder"]))]
    columns += [shares(run_codes(row, programs[source]), 4) for source in ("qwen3", "qwen3_first", "qwen35")]
    columns.append(shares(run_codes(row, plain_codes)))
    keys = [answer_key(o) for o in OPTIONS[tid]]
    scores = [sum(w * column.get(key, 0) ** 0.5 for w, column in zip(WEIGHTS, columns)) + WEIGHTS[-1] * letter
              for key, letter in zip(keys, letter_scores(row))]
    best = scores.index(max(scores))
    if keys[best] != answer_key(ANSWERS[tid]):
        ANSWERS[tid] = OPTIONS[tid][best]
        changed.append(tid)
print(f"The learned vote changed {len(changed)} of {len(DISPUTED)} disputed answers: {' '.join(changed)}")
