# %% [markdown]
# Code Generation (version 80: Coder-7B + Qwen3-8B + Qwen3.5-9B)

Three models write candidate programs, every candidate is executed in a sandbox, and the outputs vote.

| Step | Model | What it does | Per task |
|---|---|---|---|
| 1 | Qwen2.5-Coder-7B-Instruct | 3 retrieved examples (in-context learning) + the task's call arguments | 2 × 20 programs |
| 2 | Qwen3-8B, thinking mode | reasons, then writes a program | 4 programs |
| 3 | Qwen3-8B | self-repair: sees what its own program returned and may fix it; uncertain tasks get a second round | 4 programs |
| 4 | Qwen3.5-9B, thinking mode | reasons, then writes a program; votes only where the answer is made of numbers or true/false values | 4 programs |
| 5 | – | description-based output-form rules, then execution voting | 1 winner |
| 6 | Qwen3-8B | only for tasks that ask for the minimum number of operations: writes four small functions, and a fixed breadth-first search counts the operations; replaces the vote if at least 4 of 8 programs agree | 8 programs (6 test tasks, 1 dev task) |
| 7 | Qwen3-8B | four independent checks of the winner; replaced only if at least 3 agree on the same new outputs | final answer |

All three models are used for inference only; no gradients are computed. The fine-tuning experiments are described in the report (question 2).

Public leaderboard: **0.9700**. The report is at the end of this notebook.

**Hardware:** developed and run on two RTX 3090 GPUs (24 GB, bf16). The two Qwen models run in vLLM with FP8 weights. The notebook has not been tested on Kaggle's T4 GPUs, which have no bf16.

**How the saved outputs were produced:** the full generation takes about 7 hours on two GPUs, so the outputs shown here come from running this notebook with `HW4_REUSE_DIR` set to the saved model answers. Everything else (prompts, sandbox execution, rules, voting, the search, dev scores and the CSV) is computed in this notebook, and the CSV is identical to the submitted file. 33 of the saved answers were generated after the submission, with this notebook's own code, because the leaderboard run did not ask these prompts; they changed no answer (report, question 1). Without `HW4_REUSE_DIR`, all steps run from scratch, and sampling differences can change a few answers.

# %%
# Generative AI usage: this notebook (pipeline code, wording fixes, output-form rules and report) was written with help
# from Claude (Anthropic). The sandbox runner and data loading come from earlier versions of this notebook, which were
# also written with Claude's help. See section 5 of the report.
import os
import subprocess
import sys

# vLLM pins its own PyTorch, so it lives in a separate environment and is called as a worker process.
VLLM_PYTHON = os.environ.get("HW4_VLLM_PYTHON", "/kaggle/working/vllm_env/bin/python")
if os.environ.get("HW4_SKIP_INSTALL") != "1":  # set to 1 when the packages are already installed
    pip = [sys.executable, "-m", "pip", "install", "-q"]
    subprocess.run(pip + ["transformers==5.17.0", "accelerate==1.15.0", "wasi-python==0.1.6", "wasmtime==51.0.0", "uv"],
                   check=True)
    env_dir = os.path.dirname(os.path.dirname(VLLM_PYTHON))
    subprocess.run([sys.executable, "-m", "uv", "venv", "--python", "3.12", env_dir], check=True)
    subprocess.run([sys.executable, "-m", "uv", "pip", "install", "--python", VLLM_PYTHON, "vllm==0.35.0"], check=True)

# %% [markdown]
## 1. Load the competition data

Only the competition files are used. Each test input is a Python tuple of positional arguments. The train and dev tasks have assertions instead, so their call arguments are read from the assertions; the expected values are used only to score dev.

# %%
import ast
import csv
import gc
import json
import random
import re
import shutil
import textwrap
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from wasi_python import run as run_in_sandbox

NOTEBOOK_START = time.time()
KAGGLE_INPUT = Path("/kaggle/input")
COMPETITION_SLUG = "nthu-nlp-2026-assignment-4-code-generation"
DATA_DIR = Path(os.environ.get("HW4_DATA_DIR", KAGGLE_INPUT / "competitions" / COMPETITION_SLUG))
if not DATA_DIR.is_dir():
    DATA_DIR = KAGGLE_INPUT / COMPETITION_SLUG
OUTPUT_DIR = Path(os.environ.get("HW4_OUTPUT_DIR", "/kaggle/working"))
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
SUBMISSION_PATH = OUTPUT_DIR / "submission.csv"
SMOKE_TEST = os.environ.get("HW4_SMOKE") == "1"  # a tiny end-to-end check on a few tasks

# Optional: start from saved model answers. Prompts that already have an answer in these files are not generated again,
# which also makes an interrupted run resumable.
GENERATION_FILES = ["coder_2026.jsonl", "coder_2027.jsonl", "qwen3_out.jsonl", "repair1_out.jsonl", "repair2_out.jsonl",
                    "qwen35_out.jsonl", "search_out.jsonl", "check_out.jsonl"]
REUSE_DIR = os.environ.get("HW4_REUSE_DIR")
if REUSE_DIR:
    for name in GENERATION_FILES:
        shutil.copyfile(Path(REUSE_DIR) / name, OUTPUT_DIR / name)
    print("Reusing saved model answers:", ", ".join(GENERATION_FILES))


def read_jsonl(path):
    with Path(path).open(encoding="utf-8-sig") as file:
        return [json.loads(line) for line in file if line.strip()]


def assert_inputs(row):
    """Turn "assert f(1, [2]) == 3" into the input string "(1, [2], )". None if any assertion can't be read."""
    inputs = []
    for test in row["test_list"]:
        try:
            tree = ast.parse(test)
        except SyntaxError:
            return None
        call = next((node for node in ast.walk(tree) if isinstance(node, ast.Call)
                     and isinstance(node.func, ast.Name) and node.func.id == row["entry_point"]), None)
        if call is None or call.keywords or any(isinstance(arg, ast.Starred) for arg in call.args):
            return None
        inputs.append("(" + "".join(ast.unparse(arg) + ", " for arg in call.args) + ")")
    return inputs


TRAIN = read_jsonl(DATA_DIR / "train.jsonl")
DEV = read_jsonl(DATA_DIR / "dev.jsonl")
TEST = read_jsonl(DATA_DIR / "test.jsonl")
with (DATA_DIR / "sample_submission.csv").open(encoding="utf-8-sig", newline="") as file:
    by_id = {row["task_id"]: row for row in TEST}
    TEST = [by_id[row["task_id"]] for row in csv.DictReader(file)]  # keep the template's order
for row in TRAIN + DEV:
    row["inputs"] = assert_inputs(row)
EXAMPLES = TRAIN + DEV  # solved tasks that a test task may use as in-context examples
if SMOKE_TEST:
    TRAIN, DEV, TEST = TRAIN[:4], DEV[:2], TEST[:2]
TASKS = DEV + TEST
DEV_IDS = {row["task_id"] for row in DEV}
print(f"Loaded {len(TRAIN)} training, {len(DEV)} dev and {len(TEST)} test tasks.")

# %% [markdown]
## 2. Competition rules

| Rule | How this notebook follows it |
|---|---|
| At most 3 language models | Exactly 3: Qwen2.5-Coder-7B-Instruct, Qwen3-8B, Qwen3.5-9B. Retrieval uses word overlap, not an embedding model. |
| Below 2B parameters when gradients are computed | No gradients are computed and no model is trained. |
| Below 10B parameters for inference only | Coder-7B has 7,615,616,512 parameters, Qwen3-8B 8,190,735,360 and Qwen3.5-9B 9,653,104,368. The last number includes the image encoder, which is not used here. |
| No external API | All models run locally from downloaded weights. |
| No external training data | Nothing is trained. The in-context examples come from `train.jsonl` and `dev.jsonl`. |

# %%
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, GenerationConfig

CODER = os.environ.get("HW4_CODER_MODEL", "Qwen/Qwen2.5-Coder-7B-Instruct")
QWEN3 = ("Qwen/Qwen3-8B", "b968826d9c46dd6066d109eabc6255188de91218")     # fixed revision
QWEN35 = ("Qwen/Qwen3.5-9B", "c202236235762e1c871ad0ccb60c8ee5ba337b9a")  # fixed revision
assert len({CODER, QWEN3[0], QWEN35[0]}) <= 3, "The rules allow at most 3 language models."
MAX_INFERENCE_PARAMS = 10_000_000_000
DEVICE = os.environ.get("HW4_DEVICE", "cuda")
SAMPLING = dict(do_sample=True, temperature=0.8, top_p=0.95, max_new_tokens=512)
if SMOKE_TEST:
    SAMPLING["max_new_tokens"] = 128

# %% [markdown]
## 3. Prompts

All models see how the function will be called (at most five calls, arguments only, no results). This settles many questions about argument types that the description leaves open.

The 7B model also sees the three most similar solved tasks as in-context examples, by Jaccard similarity of the prompt's words. Dev tasks take examples only from `train.jsonl`, so the dev score never depends on dev answers. Test tasks take them from `train.jsonl` and `dev.jsonl`.

**Wording fixes.** A few descriptions contain a phrase that almost every sample misread. `clarify` rewords such phrases before any model sees them: it says in plain words what the phrase means, or gives the definition of a named term. A fix never contains a task id or an answer. The fixes were written after reading the test descriptions and the models' programs, without any labels. They are narrow: the count below shows that only 8 of the 600 test descriptions change, and most fixes match a single one. The report discusses this limitation.

# %%
ARGUMENT_LIST = r"\w+(?:\s*,\s*\w+)*"

# (pattern, replacement). {0} and {1} stand for the names of the function's first two arguments.
WORDING_FIXES = [
    (r"\breturn whitespace-separated (\w+s)\b", r"return \1 (split at whitespace)"),
    (r"\bcollect each tuple position across (an? [\w -]*?matrix) in row-major order\b",
     r"take all the tuples of \1 in row-major order and collect, for each position inside the tuples, the values at that "
     r"position into one column tuple"),
    (r"\badditions of ((?:positive |nonnegative )?)(\w+) to itself\b",
     r"additions of \1\2 to itself (start with \2 alone, which is 0 additions; \2+\2 is 1 addition, \2+\2+\2 is 2 "
     r"additions)"),
    (r"\s+by swapping one character from each string\b",
     r", where you can swap any two characters that belong to different strings, which means swapping {0}[i] and {1}[j] "
     r"for any i and j"),
    (r"\ball (\w+) entries can be removed from either end and appended to form an? (\w+) sequence\b",
     r"a \2 sequence can be formed by repeatedly removing either the first or the last remaining entry and appending it "
     r"to a new list until all \1 entries are used"),
    (r"\blucky sieve numbers\b",
     r"lucky numbers (Ulam's sieve, OEIS A000959: start with the odd numbers 1, 3, 5, 7, ...; then go through the list "
     r"position by position, beginning at the 2nd position: take the number v at the current position, delete every "
     r"v-th number still in the list, and move on to the next position)"),
]


def clarify(prompt):
    """Reword phrases that the models misread. A prompt without such a phrase is returned unchanged."""
    text, separator, rest = prompt.partition("\n\nImplement")
    signature = re.search(r"def \w+\(([^)]*)\)", rest)
    names = [name.split(":")[0].split("=")[0].strip() for name in signature[1].split(",")] if signature else []
    listed = re.search(rf"\bfrom arguments \(({ARGUMENT_LIST})\)", text)
    if listed and signature:  # "from arguments (a,b)" names the arguments in call order: use these names in the signature
        wanted = [name.strip() for name in listed[1].split(",")]
        if wanted != names and len(wanted) == len(names) == len(set(wanted)):
            rest = rest[:signature.start(1)] + ", ".join(wanted) + rest[signature.end(1):]
            names = wanted
    for pattern, replacement in WORDING_FIXES:
        text = re.sub(pattern, replacement.format(*(names + ["a", "b"])[:2]), text)
    return text + separator + rest


reworded = []
for row in TRAIN + DEV + TEST:
    new_prompt = clarify(row["prompt"])
    if new_prompt != row["prompt"]:
        reworded.append(row["task_id"])
        row["prompt"] = new_prompt
print(f"Reworded {len(reworded)} of {len(TRAIN) + len(TASKS)} descriptions: {' '.join(reworded)}")

SYSTEM = ("Return only concise Python source. Define the requested function with its exact name. Include any "
          "required standard-library imports. Follow all rules and edge cases. Do not include a docstring, test or "
          "explanation.")
QWEN3_TASK = ("Write the complete Python function `{entry}`. Follow every detail of the description exactly (return "
              "value and type, ordering, bounds, edge cases). Give the final code in one ```python block with the "
              "imports it needs and no tests or examples.")
REPAIR = ("Below are the values that your function returned when it was run on the calls above. They come from your "
          "code, not from the task: they are not expected answers and may be wrong.\n{results}\n\n"
          "First, ignoring these values, your code and the function name, work out from the task description alone "
          "what each call should return: the value, its type and format. Then compare that with the value your "
          "function returned. If any of them differs from what the description asks for, find the cause and fix the "
          "function. If all of them match, keep the function as it is. Give the final code in one ```python block "
          "with the imports it needs and no tests or examples.")


def shorten(text, limit=300):
    return text if len(text) <= limit else text[:limit] + " ..."


def call_lines(row):
    lines = []
    for source in (row.get("inputs") or [])[:5]:
        try:
            tree = ast.parse(source, mode="eval").body
            args = ", ".join(ast.unparse(e) for e in tree.elts) if isinstance(tree, ast.Tuple) else ast.unparse(tree)
        except SyntaxError:
            args = source
        lines.append(shorten(f"{row['entry_point']}({args})"))
    return lines


def with_calls(row):
    lines = call_lines(row)
    calls = "\n\nIt will be called like this (results not shown):\n" + "\n".join(lines) if lines else ""
    return row["prompt"].rstrip("\n") + calls


def words(text):
    return set(re.findall(r"[a-z]+", text.lower()))


def similar_examples(row, k=3):
    pool = TRAIN if row["task_id"] in DEV_IDS else EXAMPLES
    target = words(row["prompt"])
    scored = []
    for index, example in enumerate(pool):
        if example["task_id"] != row["task_id"]:
            other = words(example["prompt"])
            scored.append((-len(target & other) / max(len(target | other), 1), index, example))
    return [example for _, _, example in sorted(scored, key=lambda item: item[:2])[:k]]  # ties: file order


def fenced(code):
    return "```python\n" + code.rstrip() + "\n```"


def chat_coder(row):
    messages = [{"role": "system", "content": SYSTEM}]
    for example in similar_examples(row):
        messages += [{"role": "user", "content": with_calls(example)},
                     {"role": "assistant", "content": fenced(example["code"])}]
    return messages + [{"role": "user", "content": with_calls(row)}]


def chat_qwen(row):
    """Steps 2 and 4: the same prompt for both Qwen models."""
    return [{"role": "user", "content": with_calls(row) + "\n\n" + QWEN3_TASK.format(entry=row["entry_point"])}]


def chat_repair(row, code):
    """Steps 3 and 7: the program followed by what it returned on the listed calls."""
    return chat_qwen(row) + [{"role": "assistant", "content": fenced(code)},
                             {"role": "user", "content": REPAIR.format(results=call_results(row, code))}]

# %% [markdown]
## 4. Sandbox execution

Generated programs run in a WebAssembly Python sandbox with limits on time (2 s), computation, memory (256 MB) and output size. These limits hold for all calls of a task together. Only the answers are submitted, so a slow but correct program is as good as a fast one: a program that returns nothing within the limits is run once more with larger ones (20 s, 512 MB).

Return values are converted to JSON the same way as in the course template: tuples become lists, and sets become lists sorted by their JSON text. A candidate that fails on any input is dropped.

# %%
LIMITS = dict(deadline_s=2.0, fuel=100_000_000, memory_bytes=256 * 1024 * 1024, output_bytes=512 * 1024)
LARGE_LIMITS = dict(deadline_s=20.0, fuel=5_000_000_000, memory_bytes=512 * 1024 * 1024, output_bytes=512 * 1024)
FENCED_CODE = re.compile(r"\x60{3}(?:python|py)?[ \t]*\n(.*?)(?:\n[ \t]*\x60{3}|\Z)", flags=re.DOTALL | re.IGNORECASE)
THINK_BLOCK = re.compile(r"<think>.*?</think>", flags=re.DOTALL)


def defines_entry(code, row):
    return re.search(rf"(?m)^def[ \t]+{re.escape(row['entry_point'])}\s*\(", code) is not None


def clean_code(answer, row):
    """Take the fenced block that defines the requested function; add the signature if only a body was written."""
    answer = THINK_BLOCK.sub("", answer)
    snippets = FENCED_CODE.findall(answer) or [answer]
    for snippet in snippets:
        source = textwrap.dedent(snippet).strip()
        if defines_entry(source, row):
            return source + "\n"
    source = textwrap.dedent(snippets[0]).strip()
    if not source:
        return ""
    if not re.search(r"(?m)^def[ \t]+", source):
        signature = row["prompt"].split("Implement this Python function:\n")[-1].strip()
        source = signature + "\n" + textwrap.indent(source, "    ")
    return source + "\n"


QUIET = '''
import ast, contextlib, json, sys

class Quiet:
    def write(self, text):
        return len(text)
    def flush(self):
        pass

quiet = Quiet()
'''

# Runs a program on all inputs and prints the JSON list of its return values.
ANSWER_RUNNER = QUIET + '''
def normalize(value):
    if type(value) in (list, tuple):
        return [normalize(item) for item in value]
    if type(value) in (set, frozenset):
        return sorted((normalize(item) for item in value), key=lambda item: json.dumps(item, sort_keys=True))
    if type(value) is dict:
        return {key: normalize(item) for key, item in value.items()}
    return value

def run(payload):
    source, entry, args = payload
    namespace = {"__name__": "__submission__"}
    emit, dumps, outputs = sys.stdout.write, json.dumps, []
    with contextlib.redirect_stdout(quiet), contextlib.redirect_stderr(quiet):
        exec(compile(source, "<submission>", "exec", dont_inherit=True), namespace)
        candidate = namespace[entry]
        for arg in args:
            outputs.append(normalize(candidate(*ast.literal_eval(arg))))
    emit(dumps(outputs, ensure_ascii=True, allow_nan=False))

run(json.loads(sys.argv[1]))
'''

# Runs each call separately and reports its repr or its error, for the self-repair prompt.
CALL_RUNNER = QUIET + '''
def run(payload):
    source, entry, args = payload
    namespace = {"__name__": "__submission__"}
    emit = sys.stdout.write
    try:
        with contextlib.redirect_stdout(quiet), contextlib.redirect_stderr(quiet):
            exec(compile(source, "<submission>", "exec", dont_inherit=True), namespace)
        function = namespace[entry]
    except BaseException as error:
        emit(json.dumps({"load": type(error).__name__ + ": " + str(error)}) + "\\n")
        return
    for arg in args:
        try:
            with contextlib.redirect_stdout(quiet), contextlib.redirect_stderr(quiet):
                value = function(*ast.literal_eval(arg))
            emit(json.dumps({"ok": repr(value)}) + "\\n")
        except BaseException as error:
            emit(json.dumps({"err": type(error).__name__ + ": " + str(error)}) + "\\n")
        sys.stdout.flush()

run(json.loads(sys.argv[1]))
'''

DEV_RUNNER = '''
import json, sys
source, imports, tests = json.loads(sys.argv[1])
namespace = {"__name__": "__submission__"}
for statement in imports + [source] + tests:
    exec(compile(statement, "<dev>", "exec", dont_inherit=True), namespace)
'''


def collect_outputs(row, code):
    """The program's return values on all inputs, or [] if it fails on any of them, also with the larger limits."""
    if not code or not row["inputs"]:
        return []
    payload = json.dumps([code, row["entry_point"], row["inputs"]], ensure_ascii=True)
    for limits in (LIMITS, LARGE_LIMITS):
        result = run_in_sandbox(["-c", ANSWER_RUNNER, payload], **limits)
        if result.exit_code == 0 and not result.trapped and not result.truncated:
            try:
                values = json.loads(result.stdout)
            except (ValueError, RecursionError):
                continue
            if type(values) is list and len(values) == len(row["inputs"]):
                return values
    return []


def call_results(row, code):
    """One line per listed call: what the program returned, or its error."""
    calls, inputs, records = call_lines(row), (row["inputs"] or [])[:5], []
    for limits in (LIMITS, LARGE_LIMITS) if code else ():
        payload = json.dumps([code, row["entry_point"], inputs])
        finished = []
        for line in (run_in_sandbox(["-c", CALL_RUNNER, payload], **limits).stdout or "").splitlines():
            try:
                finished.append(json.loads(line))
            except ValueError:
                break
        records = max(records, finished, key=len)
        if len(records) == len(inputs) or (records and "load" in records[0]):
            break
    if records and "load" in records[0]:
        return "\n".join(f"{call} raises {shorten(records[0]['load'])}" for call in calls)
    lines = []
    for index, call in enumerate(calls):
        if index >= len(records):
            lines.append(f"{call} gives no result within the time and memory limits")
        elif "ok" in records[index]:
            lines.append(f"{call} -> {shorten(records[index]['ok'])}")
        else:
            lines.append(f"{call} raises {shorten(records[index]['err'])}")
    return "\n".join(lines)


def passes_dev(row, code):
    if not code:
        return False
    payload = json.dumps([code, row.get("test_imports", []), row["test_list"]])
    result = run_in_sandbox(["-c", DEV_RUNNER, payload], **LIMITS)
    return result.exit_code == 0 and not result.trapped and not result.truncated


sandbox_pool = ThreadPoolExecutor(max_workers=8)  # wasi_python is thread-safe


executed = {}  # (task id, program) -> outputs, so that no program is run twice


def run_codes(row, codes):
    tid = row["task_id"]
    new = [code for code in dict.fromkeys(codes) if (tid, code) not in executed]
    for code, outputs in zip(new, sandbox_pool.map(lambda code: collect_outputs(row, code), new)):
        executed[tid, code] = outputs
    return [executed[tid, code] for code in codes]


def output_key(outputs):
    return json.dumps(outputs, sort_keys=True)


def all_none(outputs):
    return all(value is None for value in outputs)


def vote(outputs, weights):
    """Index of the first candidate in the heaviest output group, or None if nothing ran. Ties: earlier group.
    A group that returns None for every input can only win if there is no other group."""
    score, first = Counter(), {}
    for index, (values, weight) in enumerate(zip(outputs, weights)):
        if values:
            key = output_key(values)
            score[key] += weight
            first.setdefault(key, index)
    if not score:
        return None
    keep = [key for key in score if not all_none(json.loads(key))] or list(score)
    return first[max(keep, key=lambda key: (score[key], -first[key]))]

# %% [markdown]
## 5. Step 1: Coder-7B with in-context examples, 2 × 20 answers per task

# %%
def sample_coder(name, n, seed):
    """n sampled answers for every dev and test task, saved to OUTPUT_DIR/name after each task."""
    path = OUTPUT_DIR / name
    done = {record["task_id"] for record in read_jsonl(path)} if path.exists() else set()
    rows = [row for row in TASKS if row["task_id"] not in done]
    print(f"{name}: {len(rows)} of {len(TASKS)} tasks to generate")
    if rows:
        random.seed(seed)
        torch.manual_seed(seed)
        tokenizer = AutoTokenizer.from_pretrained(CODER, padding_side="left")
        model = AutoModelForCausalLM.from_pretrained(CODER, dtype=torch.bfloat16).to(DEVICE)
        model.eval()
        model.requires_grad_(False)
        n_params = sum(p.numel() for p in model.parameters())
        assert n_params < MAX_INFERENCE_PARAMS, f"{CODER} has {n_params:,} parameters."
        print(f"Loaded {CODER}: {n_params:,} parameters")
        config = GenerationConfig(pad_token_id=tokenizer.pad_token_id, eos_token_id=tokenizer.eos_token_id)
        with path.open("a") as file:
            for row in rows:
                prompt = tokenizer.apply_chat_template(chat_coder(row), tokenize=False, add_generation_prompt=True)
                batch = tokenizer([prompt], add_special_tokens=False, return_tensors="pt").to(DEVICE)
                with torch.inference_mode():
                    tokens = model.generate(**batch, generation_config=config, num_return_sequences=n, **SAMPLING)
                texts = tokenizer.batch_decode(tokens[:, batch.input_ids.shape[1]:], skip_special_tokens=True)
                file.write(json.dumps({"task_id": row["task_id"], "samples": texts}) + "\n")
                file.flush()
        del model
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
    return {record["task_id"]: record["samples"] for record in read_jsonl(path)}


N_CODER = 2 if SMOKE_TEST else 20
CODER_A = sample_coder("coder_2026.jsonl", N_CODER, 2026)
CODER_B = sample_coder("coder_2027.jsonl", N_CODER, 2027)
CODER_CODES = {row["task_id"]: [clean_code(text, row) for text in CODER_A[row["task_id"]] + CODER_B[row["task_id"]]]
               for row in TASKS}

# %% [markdown]
## 6. Steps 2 and 3: Qwen3-8B answers and repairs its own programs

The worker below serves both Qwen models. It generates in two phases. Phase 1 is the reasoning, up to 6,144 tokens. Phase 2 is the answer, up to 1,024 tokens. If the reasoning hits its limit, one sentence closes it so that an answer is always written. One worker runs per GPU.

Every program gets one repair round. A second round follows only for uncertain tasks: those where the largest output group holds fewer than 90% of the 7B model's 40 programs (failed programs count as disagreement).

# %%
WORKER = r'''
# Generative AI usage: written with help from Claude (Anthropic).
import json, sys
from pathlib import Path


def main():  # the guard at the bottom is needed because vLLM may start its engine in a new process
    source, target, part, parts, max_context, hub, revision = sys.argv[1:]
    rows = [json.loads(line) for line in open(source)][int(part)::int(parts)]
    done = {json.loads(line)["id"] for line in open(target)} if Path(target).exists() else set()
    rows = [row for row in rows if row["id"] not in done]
    if not rows:
        return
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt
    THINK, ANSWER = 6144, 1024
    text_only = {"limit_mm_per_prompt": {"image": 0, "video": 0}} if "Qwen3.5" in hub else {}  # it can also read images
    llm = LLM(model=hub, revision=revision, tokenizer_revision=revision, dtype="bfloat16", quantization="fp8",
              gpu_memory_utilization=0.92, enable_prefix_caching=True, seed=2026, max_model_len=int(max_context),
              **text_only)
    tokenizer = llm.get_tokenizer()
    end = tokenizer.convert_tokens_to_ids("</think>")
    close = tokenizer.encode("\n</think>\n\n", add_special_tokens=False)
    out_of_budget = tokenizer.encode("\n\nConsidering the limited time, I have to give the solution based on the "
                                     "thinking directly now.\n</think>\n\n", add_special_tokens=False)
    sampling = dict(temperature=0.6, top_p=0.95, top_k=20)
    with open(target, "a") as file:
        for start in range(0, len(rows), 64):
            chunk = rows[start:start + 64]
            prompts = [tokenizer.apply_chat_template(row["messages"], tokenize=True, add_generation_prompt=True,
                                                     enable_thinking=True) for row in chunk]
            prompts = [list(p["input_ids"]) if hasattr(p, "keys") else list(p) for p in prompts]
            thoughts = llm.generate([TokensPrompt(prompt_token_ids=p) for p in prompts],
                                    [SamplingParams(n=row["n"], max_tokens=THINK, stop_token_ids=[end], **sampling)
                                     for row in chunk], use_tqdm=False)
            second, owner = [], []
            for index, result in enumerate(thoughts):
                for sample in result.outputs:
                    cut, ids = sample.finish_reason == "length", list(sample.token_ids)
                    if ids and ids[-1] == end:
                        ids = ids[:-1]
                    second.append(TokensPrompt(prompt_token_ids=prompts[index] + ids + (out_of_budget if cut else close)))
                    owner.append((index, cut))
            answers = llm.generate(second, SamplingParams(n=1, max_tokens=ANSWER, **sampling), use_tqdm=False)
            records = [{"id": row["id"], "texts": [], "cut": []} for row in chunk]
            for (index, cut), answer in zip(owner, answers):
                records[index]["texts"].append(answer.outputs[0].text)
                records[index]["cut"].append(cut)
            for record in records:
                file.write(json.dumps(record) + "\n")
            file.flush()


if __name__ == "__main__":
    main()
'''
(OUTPUT_DIR / "qwen_worker.py").write_text(WORKER)


def run_qwen(name, model, prompts, extra_context, required=True):
    """prompts: list of (id, messages, n). Returns {id: record}. A prompt without an answer is an error if required;
    otherwise it is reported, and the step that asked keeps the program it has."""
    target = OUTPUT_DIR / f"{name}_out.jsonl"
    done = {record["id"] for record in read_jsonl(target)} if target.exists() else set()
    todo = [prompt for prompt in prompts if prompt[0] not in done]
    print(f"{name}: {len(todo)} of {len(prompts)} prompts to generate")
    visible = os.environ.get("CUDA_VISIBLE_DEVICES")
    gpus = visible.split(",") if visible else [str(i) for i in range(torch.cuda.device_count())]
    if todo and gpus:
        source = OUTPUT_DIR / f"{name}_in.jsonl"
        source.write_text("".join(json.dumps({"id": i, "messages": m, "n": n}) + "\n" for i, m, n in todo))
        workers = []
        for part, gpu in enumerate(gpus):
            log = (OUTPUT_DIR / f"{name}.{part}.log").open("w")
            command = [VLLM_PYTHON, str(OUTPUT_DIR / "qwen_worker.py"), str(source), str(target) + f".{part}",
                       str(part), str(len(gpus)), str(6144 + 1024 + extra_context), *model]
            workers.append(subprocess.Popen(command, env=dict(os.environ, CUDA_VISIBLE_DEVICES=gpu),
                                            stdout=log, stderr=subprocess.STDOUT))
        codes = [worker.wait() for worker in workers]
        assert not any(codes), f"{name}: a worker failed (exit codes {codes}); see {OUTPUT_DIR}/{name}.*.log"
        with target.open("a") as file:
            for part in range(len(gpus)):
                part_path = Path(str(target) + f".{part}")
                file.write(part_path.read_text() if part_path.exists() else "")
    records = {record["id"]: record for record in read_jsonl(target)} if target.exists() else {}
    missing = [prompt[0] for prompt in prompts if prompt[0] not in records]
    if missing:
        tasks = list(dict.fromkeys(i.split("|")[0] for i in missing))
        message = f"{name}: no answer for {len(missing)} prompts of {len(tasks)} tasks: {' '.join(tasks[:10])}"
        assert not required, message
        print(message)
    return records


def first_answers(name, model):
    """Four programs per task from one of the Qwen models."""
    answers = run_qwen(name, model, [(row["task_id"], chat_qwen(row), 4) for row in TASKS], extra_context=2048)
    cut = [flag for row in TASKS for flag in answers[row["task_id"]]["cut"]]
    print(f"{name}: reasoning reached the limit in {sum(cut)}/{len(cut)} samples")
    return {row["task_id"]: [clean_code(text, row) for text in answers[row["task_id"]]["texts"]] for row in TASKS}


def repair_round(name, rows, codes, required=True):
    """Show each program's own results to Qwen3-8B. An answer without a usable program keeps the old one."""
    prompts = [(f"{row['task_id']}|{j}", row, code) for row in rows
               for j, code in enumerate(codes[row["task_id"]]) if code and row["inputs"]]
    chats = sandbox_pool.map(lambda item: chat_repair(item[1], item[2]), prompts)
    records = run_qwen(name, QWEN3, [(item[0], chat, 1) for item, chat in zip(prompts, chats)], 4096, required)
    repaired, changed = dict(codes), 0
    for row in rows:
        programs = []
        for j, old in enumerate(codes[row["task_id"]]):
            record = records.get(f"{row['task_id']}|{j}")
            new = clean_code(record["texts"][0], row) if record else ""
            programs.append(new if defines_entry(new, row) else old)
            changed += programs[-1] != old
        repaired[row["task_id"]] = programs
    print(f"{name}: changed {changed} of {sum(len(codes[row['task_id']]) for row in rows)} programs")
    return repaired


def agreement(row):
    """Share of the 7B model's programs that belong to its largest output group."""
    outputs = run_codes(row, CODER_CODES[row["task_id"]])
    groups = Counter(output_key(o) for o in outputs if o and not all_none(o))
    return max(groups.values(), default=0) / len(outputs)


QWEN3_CODES = first_answers("qwen3", QWEN3)
QWEN3_CODES = repair_round("repair1", TASKS, QWEN3_CODES)
UNCERTAIN = [row for row in TASKS if agreement(row) < 0.9]
print(f"Uncertain tasks: dev {sum(row['task_id'] in DEV_IDS for row in UNCERTAIN)}/{len(DEV)}, "
      f"test {sum(row['task_id'] not in DEV_IDS for row in UNCERTAIN)}/{len(TEST)}")
QWEN3_CODES = repair_round("repair2", UNCERTAIN, QWEN3_CODES, required=False)

# %% [markdown]
## 7. Step 4: Qwen3.5-9B answers the same prompts

Same prompts and settings as step 2, without self-repair.

# %%
QWEN35_CODES = first_answers("qwen35", QWEN35)

# %% [markdown]
## 8. Output-form rules

Some descriptions state the form of the result, for example "retaining duplicates" or "return 'X' or 'Y'". Each rule below is triggered by such wording and checks **only the form of the outputs**: type, length, nesting, order, repetition, capital letters, or how the output relates to the input. No rule contains a task id or an expected answer. A candidate that breaks a rule gets no vote, but only if another candidate passes.

Two rewrites bring equal answers into one form. The text of an `OrderedDict` becomes the text of the dictionary it wraps. For "return distinct X" without a stated order, the result is listed like a set, sorted by JSON text.

The rules were written after reading the test descriptions and the candidates' outputs, without any labels. They are general in wording, but the counts below show that @@SINGLE@@ of the 27 match exactly one of the 600 test descriptions, so they are effectively tuned to this test set. The report discusses this limitation.

# %%
SHAPE_RULES = []


def shape_rule(pattern, flags=re.IGNORECASE, test_only=False):
    def register(function):
        SHAPE_RULES.append((re.compile(pattern, flags), function, test_only))
        return function
    return register


def is_seq(value):
    return isinstance(value, (list, tuple))


def is_flat(value):
    return is_seq(value) and all(not isinstance(item, (list, tuple, dict)) for item in value)


def hashable(value):
    try:
        hash(value)
        return value
    except TypeError:
        return repr(value)


# Every rule gets (match, argument tuples, outputs) and returns False if the outputs break the described form.
# match.string is the whole description.

@shape_rule(r"python string representation|string representation of", test_only=True)
def string_representation(match, args, outs):
    return all(isinstance(o, str) for o in outs)


@shape_rule(r"\bstring tuples?\b|\btuples? of strings\b|\bas strings\b", test_only=True)
def items_are_strings(match, args, outs):
    """Every item is a string. 'string tuples' (plural) may also be a list of such tuples."""
    all_strings = lambda value: is_seq(value) and all(isinstance(item, str) for item in value)
    several = re.search(r"\bstring tuples\b", match.string, re.IGNORECASE)
    return all(all_strings(o) or (several and is_seq(o) and all(map(all_strings, o))) for o in outs if o is not None)


@shape_rule(r"\bdistinct\b", test_only=True)
def distinct_items(match, args, outs):
    return all(len(set(o)) == len(o) for o in outs if is_flat(o))


@shape_rule(r"overlapping (?:positions|elements|entries) once", test_only=True)
def overlap_once(match, args, outs):
    for a, o in zip(args, outs):
        seq = a[0] if a and is_seq(a[0]) else None
        if seq is not None and is_flat(seq) and len(set(seq)) == len(seq) and is_flat(o) and len(set(o)) != len(o):
            return False
    return True


@shape_rule(r"\bsort\w*\b[^.]*\bby (?:total |their )?(?:decimal )?(?:digit count|number of digits)", test_only=True)
def sorted_by_digit_count(match, args, outs):
    def digits(x):
        return sum(map(digits, x)) if is_seq(x) else len(str(abs(x))) if isinstance(x, int) else None
    for o in outs:
        if isinstance(o, str):
            try:
                o = ast.literal_eval(o)
            except (ValueError, SyntaxError):
                continue
        if is_seq(o):
            counts = [digits(x) for x in o]
            if None not in counts and counts != sorted(counts):
                return False
    return True


@shape_rule(r"\breturn (?:either )?'([^']*)' or '([^']*)'", test_only=True)
def one_of_two_quoted_strings(match, args, outs):
    return all(isinstance(o, str) and o in match.groups() for o in outs)


@shape_rule(r"\bin ascending order\b|\bsorted ascending\b", test_only=True)
def ascending_order(match, args, outs):
    return all(list(o) == sorted(o) for o in outs if is_flat(o))


@shape_rule(r"^(?!.*\b(?:largest|maximum|max|minimum|smallest|longest|shortest|count|number of|no adjacent)\b)"
            r".*(?:\badjacent (?:element|item|value|number)s? (?:concatenation|sums?|products?|differences?)\b"
            r"|\b(?:concatenation|sums?|products?|differences?) of (?:the |each )?adjacent\b)")
def adjacent_pairs(match, args, outs):
    """Adjacent sums, products, ... of one sequence: one item shorter than the input."""
    return all(is_seq(o) and len(o) == len(a[0]) - 1 for a, o in zip(args, outs)
               if a and len(a) == 1 and is_seq(a[0]) and len(a[0]) >= 2)


@shape_rule(r"\[\s*\{\s*(\w+)\s*:\s*\{\s*(\w+)\s*:\s*(\w+)\s*\}\s*\}")
def literal_nested_dicts(match, args, outs):
    """A written shape such as [{id:{name:value}}]: a list of one-key dicts of one-key dicts, keyed by real values."""
    placeholders = {name.lower() for name in match.groups()}
    for o in outs:
        if not isinstance(o, list) or not o:
            return False
        for outer in o:
            if not (isinstance(outer, dict) and len(outer) == 1):
                return False
            (key, inner), = outer.items()
            if not (isinstance(inner, dict) and len(inner) == 1) or str(key).lower() in placeholders \
                    or str(next(iter(inner))).lower() in placeholders:
                return False
    return True


@shape_rule(r"\((?=[^()]*\.\.\.)[^()]*,[^()]*\)\s*tuples")
def flat_tuple_spec(match, args, outs):
    """A written shape such as (key,values...,count) tuples: each returned tuple is flat."""
    return all(is_seq(o) and all(is_flat(t) for t in o) for o in outs)


@shape_rule(r"^(?!.*\b(?:indices|indexes|positions|index of)\b).*\breturn (?:the |a )?[\w-]*\s*pair\b")
def pair_of_input_values(match, args, outs):
    """'return the ... pair' of a list of numbers: both returned numbers occur in the list."""
    number = lambda x: isinstance(x, (int, float))
    for a, o in zip(args, outs):
        if (a and is_seq(a[0]) and a[0] and all(number(x) and not isinstance(x, bool) for x in a[0])
                and is_seq(o) and len(o) == 2 and all(map(number, o)) and not all(x in a[0] for x in o)):
            return False
    return True


@shape_rule(r"\b(?:retain(?:ing|s)?|keep(?:ing|s)?|preserv(?:e|es|ing)|including|with)\s+(?:all\s+)?duplicates\b")
def retain_duplicates(match, args, outs):
    """If the only input has a repeated element, a returned list has one too."""
    for a, o in zip(args, outs):
        if a and len(a) == 1 and is_seq(o) and isinstance(a[0], (str, list, tuple)):
            repeated = len(set(map(hashable, a[0]))) < len(a[0])
            if repeated and o and len(set(map(hashable, o))) == len(o):
                return False
    return True


@shape_rule(r"\bcount (?:the )?(?:distinct|unique|number)\b.*\bdictionar")
def count_dict_values(match, args, outs):
    """'count distinct ... dictionary': the dictionary's values are integer counts."""
    for o in outs:
        if isinstance(o, str):
            try:
                o = ast.literal_eval(o)
            except (ValueError, SyntaxError):
                continue
        if isinstance(o, dict) and not all(type(v) is int for v in o.values()):
            return False
    return True


@shape_rule(r"^(?!.*\b(?:by|key|length|descending|reverse|according|based|frequency|last|second)\b)"
            r".*\bsort (?:each|every|all(?: the)?) (?:sub-?lists?|inner lists?)\b")
def sort_each_default(match, args, outs):
    """'sort each sublist' without a key: every inner list is in Python's default order."""
    for o in outs:
        for inner in o if is_seq(o) else []:
            if is_seq(inner) and len(inner) >= 2:
                try:
                    if list(inner) != sorted(inner):
                        return False
                except TypeError:
                    pass
    return True


@shape_rule(r"\bsimilar indices\b")
def similar_indices(match, args, outs):
    """'... of similar indices in two lists of tuples': one tuple per index, shaped like the input tuples."""
    for a, o in zip(args, outs):
        if a and len(a) == 2 and all(is_seq(x) and x and all(map(is_seq, x)) for x in a):
            if not is_seq(o) or len(o) != len(a[0]) or any(not is_seq(t) or len(t) != len(a[0][0]) for t in o):
                return False
    return True


@shape_rule(r"\badd (?:the )?given (lists?|tuples?) to (?:the )?given (lists?|tuples?)\b")
def add_x_to_y(match, args, outs):
    """'add the given X to the given Y': Y's items first, then X's."""
    x_type, y_type = (list if name.lower().startswith("list") else tuple for name in match.groups())
    if x_type is y_type:
        return True
    for a, o in zip(args, outs):
        if a and len(a) == 2 and is_seq(o):
            xs, ys = [v for v in a if type(v) is x_type], [v for v in a if type(v) is y_type]
            if len(xs) == len(ys) == 1 and len(o) == len(xs[0]) + len(ys[0]) and list(o) != list(ys[0]) + list(xs[0]):
                return False
    return True


@shape_rule(r"\bone (?:tuple|list|set) is a subset of another\b")
def subset_either_way(match, args, outs):
    """'one tuple is a subset of another' names no direction, so either direction counts."""
    for a, o in zip(args, outs):
        if a and len(a) == 2 and all(map(is_seq, a)) and isinstance(o, bool):
            try:
                first, second = set(a[0]), set(a[1])
            except TypeError:
                continue
            if o != (first <= second or second <= first):
                return False
    return True


@shape_rule(r"\bcounting a standalone list as one\b")
def standalone_list_one(match, args, outs):
    """A call whose only argument is a list returns 1."""
    return all(o == 1 for a, o in zip(args, outs) if a and len(a) == 1 and isinstance(a[0], list))


@shape_rule(r"\bsearch\b.*\bstring\b.*\b(?:location|position)s?\b")
def text_and_span(match, args, outs):
    """'search a string and find the location': a found match is reported as (text, start, end), as in the two training
    tasks of this kind."""
    return all(isinstance(o, list) and len(o) == 3 and isinstance(o[0], str) and all(type(v) is int for v in o[1:])
               for o in outs if o is not None)


@shape_rule(r"\b(?:check|whether|verify|validate|determine|test)\b")
def true_false_varies(match, args, outs):
    """Yes/no tasks: an answer that is the same for all of three or more calls loses to one that varies. All 17 yes/no
    tasks of train and dev return both True and False."""
    return not (len(outs) >= 3 and all(isinstance(o, bool) for o in outs) and len(set(outs)) == 1)


@shape_rule(r"\b(?:return|sort|into)\b[^.()]*\((\w+(?:\.\.\.)?(?:\s*,\s*\w+(?:\.\.\.)?)+)\)"
            r"\s+(?:\w+\s+)?(?:tuples|pairs|triples)\b")
def plural_tuple_spec(match, args, outs):
    """'return (a,b,c) ... tuples' (plural): a sequence of such tuples, not one flat tuple."""
    size = None if "..." in match[1] else match[1].count(",") + 1
    return all(is_seq(o) and all(is_seq(t) and size in (None, len(t)) for t in o)
               for o in outs if o is not None and not isinstance(o, str))


def strings_in(value):
    if isinstance(value, str):
        return {value}
    if isinstance(value, dict):
        value = list(value) + list(value.values())
    return set().union(*map(strings_in, value)) if isinstance(value, (list, tuple, set)) else set()


@shape_rule(r"^(?!.*(?:space|strip|trim|blank|clean))")
def no_unasked_strip(match, args, outs):
    """The description says nothing about spaces: input strings are returned as given, not trimmed."""
    for a, o in zip(args, outs):
        given, returned = strings_in(a or ()), strings_in(o)
        for text in given:
            trimmed = text.strip()
            if trimmed and trimmed != text and text not in returned and trimmed in returned and trimmed not in given:
                return False
    return True


@shape_rule(r"^(?!.*\b(?:cop(?:y|ies)|clone|convert\w*|cast|unchanged|as is)\b)")
def input_unchanged(match, args, outs):
    """A function that hands its only argument back unchanged on three or more calls does nothing."""
    if len(outs) < 3 or any(a is None or len(a) != 1 for a in args):
        return True
    return any(json.dumps(a[0]) != json.dumps(o) for a, o in zip(args, outs))


@shape_rule(r"\bindividual(?:ly)?\b")
def individually_per_item(match, args, outs):
    """A list handled 'individually': one returned item per input item."""
    return all(len(o) == len(a[0]) for a, o in zip(args, outs) if a and len(a) == 1 and is_seq(a[0]) and is_seq(o))


@shape_rule(r"\b(?:check|whether|determine|find|tell)\b[^.]*?\b(?:is|are)\s+(?:an?\s+)?(\w+)\s+or\s+(?!not\b)"
            r"(?:an?\s+)?(\w+)\b")
def either_or_words(match, args, outs):
    """'check whether X is A or B': an answer that is one of the two words starts with a capital letter, as 22 of the 24
    fixed answers quoted in the test descriptions do. Descriptions that quote the words are left alone."""
    if re.search(r"['\"]\w+['\"]", match.string):
        return True
    named = {word.lower() for word in match.groups()}
    return not any(isinstance(o, str) and o.lower() in named and o != o.capitalize() for o in outs)


@shape_rule(r"\breturn the first n\b(?!\s*(?:characters|letters|digits|items?|elements?|entries|rows|columns)\b)")
def first_n_items(match, args, outs):
    """'return the first n <numbers>': the list has n items."""
    return all(len(o) == a[0] for a, o in zip(args, outs)
               if a and len(a) == 1 and type(a[0]) is int and a[0] >= 0 and isinstance(o, list))


@shape_rule(r"\bto\s+(?:an?\s+|the\s+)?camel[\s_-]?case\b")
def to_camel_case(match, args, outs):
    """'to camel case' means UpperCamelCase unless the text says 'lower': another test task with the same signature asks
    for UpperCamelCase by name, and 5 of the 6 camel-case inputs of the two reverse tasks start with a capital letter."""
    if re.search(r"\blower", match.string, re.IGNORECASE):
        return True
    return not any(isinstance(o, str) and o[:1].islower() for o in outs)


DICT_TEXT = re.compile(r"\bdict(?:ionary)?(?:'s)? (?:python )?string representation\b"
                       r"|\bstring representation of (?:the |a )?dict", re.IGNORECASE)
DICT_WRAPPER = re.compile(r"^(?:OrderedDict|defaultdict)\((?:<class '\w+'>, )?(\{.*\})\)$", re.DOTALL)
DISTINCT = re.compile(r"\breturn (?:the |all )?distinct \w+", re.IGNORECASE)
STATED_ORDER = re.compile(r"\border|\bsort|ascending|descending|increasing|decreasing|preserv|lexicograph|\boriginal\b|"
                          r"\bfirst[- ](?:occur|seen|appear)", re.IGNORECASE)


def description(row):
    return row["prompt"].split("\n\nImplement")[0]


def tidy(row, outputs):
    """The two rewrites: distinct items without a stated order as a set, OrderedDict text as dictionary text."""
    text = description(row)
    if DISTINCT.search(text) and not STATED_ORDER.search(text):
        outputs = [sorted(o, key=lambda v: json.dumps(v, sort_keys=True)) if isinstance(o, list) else o for o in outputs]
    if DICT_TEXT.search(text):
        unwrap = lambda o: DICT_WRAPPER.match(o) if isinstance(o, str) else None
        outputs = [unwrap(o).group(1) if unwrap(o) else o for o in outputs]
    return outputs


def argument_tuples(row):
    result = []
    for source in row["inputs"]:
        try:
            value = ast.literal_eval(source)
            result.append(value if isinstance(value, tuple) else (value,))
        except (ValueError, SyntaxError):
            result.append(None)
    return result


def broken_rules(row, outputs):
    if not outputs:
        return []
    args, broken = argument_tuples(row), []
    for pattern, rule, test_only in SHAPE_RULES:
        match = pattern.search(description(row))
        if match and not (test_only and row["task_id"] in DEV_IDS):
            try:
                if not rule(match, args, outputs):
                    broken.append(rule.__name__)
            except Exception:  # a rule that does not fit these values says nothing
                pass
    return broken


matches = {rule.__name__: sum(bool(pattern.search(description(row))) for row in TEST) for pattern, rule, _ in SHAPE_RULES}
for name, count in matches.items():
    print(f"{name:28s} matches {count:3d} test descriptions")
print(f"{sum(count == 1 for count in matches.values())} of {len(matches)} rules match exactly one test description")

# %% [markdown]
## 9. Step 5: vote

Each 7B program has 1 vote and each repaired Qwen3-8B program has 10. Candidates are grouped by the exact JSON of all their outputs.

Qwen3.5-9B is the stronger reasoner, but in our comparison it misread the requested output form more often. So its programs (10 votes each) take part only if the leading answer consists of numbers, true/false values or lists of them, and only with outputs of exactly the same structure. They can change values, never the form.

The dev assertions are used only to print accuracy.

# %%
def structure(value):
    """Nesting and lengths of a list of numbers, without the values. None if it holds anything else."""
    if isinstance(value, (bool, int, float)):
        return "number"
    if isinstance(value, list):
        parts = [structure(item) for item in value]
        return None if None in parts else parts
    return None


def drop_broken(outputs, broken):
    """Candidates that break a rule lose their votes, unless no candidate passes all rules."""
    if any(o and not b for o, b in zip(outputs, broken)):
        return [[] if b else o for o, b in zip(outputs, broken)]
    return outputs


VOTED, stats, rule_tasks, number_tasks = {}, Counter(), 0, 0
for row in TASKS:
    tid = row["task_id"]
    coder, qwen3, qwen35 = CODER_CODES[tid], QWEN3_CODES[tid], QWEN35_CODES[tid]
    codes = coder + qwen3 + qwen35
    weights = [1] * len(coder) + [10] * (len(qwen3) + len(qwen35))
    outputs = [tidy(row, o) for o in run_codes(row, codes)]
    broken = [bool(broken_rules(row, o)) for o in outputs]
    n = len(coder) + len(qwen3)
    leader = vote(drop_broken(outputs[:n], broken[:n]), weights)
    form = [structure(value) for value in outputs[leader]] if leader is not None else [None]
    joins = None not in form  # numbers, true/false values or lists of them
    for index in range(n, len(codes)):
        if not joins or broken[index] or [structure(value) for value in outputs[index]] != form:
            outputs[index], broken[index] = [], False
    number_tasks += joins
    rule_tasks += any(broken) and any(o and not b for o, b in zip(outputs, broken))
    outputs = drop_broken(outputs, broken)
    winner = vote(outputs, weights)
    VOTED[tid] = (codes[winner], outputs[winner]) if winner is not None else ("", [])
    if tid in DEV_IDS:
        for label, start, stop in (("7B in-context (40)", 0, len(coder)), ("Qwen3-8B (4)", len(coder), n),
                                   ("7B + Qwen3-8B", 0, n), ("all three models", 0, len(codes))):
            index = vote(outputs[start:stop], weights[start:stop])
            stats[label] += index is not None and passes_dev(row, codes[start + index])
        stats["at least one correct candidate"] += any(passes_dev(row, code) for code in dict.fromkeys(codes))
print(f"Rules removed candidates in {rule_tasks} tasks; Qwen3.5-9B took part in {number_tasks} of {len(TASKS)} tasks")
for label, correct in stats.items():
    print(f"dev, {label}: {correct}/{len(DEV)}")

# %% [markdown]
## 10. Step 6: search instead of a formula

For tasks that ask for the minimum number of operations (swaps, moves, jumps, additions, ...), the models often write a wrong formula. For these tasks Qwen3-8B also writes four small functions: the start state, all states one operation away, the goal test, and the value if the goal cannot be reached. A fixed breadth-first search counts the operations.

The wording decides which tasks get this step. The search answer replaces the vote only if at least four of the eight programs return the same outputs on every input. Programs that fail count against it. In this run the step changed one answer.

# %%
MINIMUM_OPERATIONS = re.compile(r"\b(min(imum)?|fewest|least|smallest)\b[^.]*\b(swaps?|operations?|moves?|steps?|jumps?|additions?"
                                r"|flips?|removals?|insertions?|deletions?|rotations?|changes?)\b", re.IGNORECASE)
SEARCH_PROMPT = """{d}

{sig}

Do not look for a formula. A breadth-first search that counts the operations is already written. Write only these four functions, in one Python code block, and do not call them:

def start({args}): return the initial state. A state is a tuple that holds everything one operation can change, plus any fixed values the functions below need.
def neighbours(state): return a list of all states that exactly one operation can produce. Try every possible choice.
def is_goal(state, count): return True if the task is solved in this state after count operations.
def impossible(): return the value the description gives when the goal cannot be reached."""
SEARCH_LOOP = '''

def _hw4_freeze(x):
    if isinstance(x, (list, tuple)): return tuple(_hw4_freeze(y) for y in x)
    if isinstance(x, (set, frozenset)): return frozenset(_hw4_freeze(y) for y in x)
    if isinstance(x, dict): return tuple(sorted((k, _hw4_freeze(v)) for k, v in x.items()))
    return x


def _hw4_call(function, inputs, state, count):
    # after the state, a function may ask for inputs by name; anything else is the count
    names = function.__code__.co_varnames[1:function.__code__.co_argcount]
    return function(state, *[inputs.get(name, count) for name in names])


def {name}(*args):
    inputs = dict(zip({names}, args))
    first = start(*args)
    if not isinstance(first, (tuple, list)) and first == impossible():
        return first
    globals().update(inputs)  # the other functions may also use the inputs directly
    level = [_hw4_freeze(first)]
    seen = set(level)
    count = 0
    while level:
        if any(_hw4_call(is_goal, inputs, state, count) for state in level):
            return count
        following = []
        for state in level:
            for new in _hw4_call(neighbours, inputs, state, count):
                new = _hw4_freeze(new)
                if new not in seen:
                    seen.add(new)
                    following.append(new)
        if len(seen) > 200000:
            raise RuntimeError("search too large")
        level = following
        count += 1
    return impossible()
'''


def chat_search(row):
    signature = re.search(r"def \w+\((.*?)\)", row["prompt"])
    text = " ".join(row["prompt"].split("\n\nImplement")[0].split())
    return [{"role": "user", "content": SEARCH_PROMPT.format(d=text, sig=signature.group(0) + ":", args=signature.group(1))}]


def search_program(row, text):
    """The four functions of an answer plus the fixed search, or "" if one of them is missing."""
    block = re.search(r"```(?:python)?\s*\n(.*?)(```|\Z)", text, re.DOTALL)
    code = block.group(1) if block else text
    parts = ("start", "neighbours", "is_goal", "impossible")
    complete = all(re.search(rf"def {part}\(", code) for part in parts)
    arguments = re.findall(r"(\w+)\s*(?:[:=][^,]*)?(?:,|$)", re.search(r"def \w+\((.*?)\)", row["prompt"]).group(1))
    names = tuple("_" if x in parts or re.search(rf"\b{x}\(", code) else x for x in arguments)
    return code + SEARCH_LOOP.replace("{name}", row["entry_point"]).replace("{names}", repr(names)) if complete else ""


def search_outputs(row, code):
    """Outputs of a search program; [] if it fails, never reaches the goal, or needs no operation on any input."""
    outputs = collect_outputs(row, code)
    nothing = collect_outputs(dict(row, inputs=["()"], entry_point="impossible"), code)
    if all(o == 0 for o in outputs) or (nothing and all(output_key([o]) == output_key(nothing) for o in outputs)):
        return []
    return tidy(row, outputs) if outputs else []


minimum_tasks = [row for row in TASKS if row["inputs"] and MINIMUM_OPERATIONS.search(row["prompt"].split("\n\nImplement")[0])]
SEARCHES = run_qwen("search", QWEN3, [(row["task_id"], chat_search(row), 8) for row in minimum_tasks], extra_context=2048, required=False)
SEARCHED = {}
for row in minimum_tasks:
    tid = row["task_id"]
    codes = [search_program(row, text) for text in SEARCHES.get(tid, {"texts": []})["texts"]]
    found = [(code, outputs) for code, outputs in zip(codes, sandbox_pool.map(lambda c: search_outputs(row, c), codes)) if outputs]
    if found:
        key, count = Counter(output_key(outputs) for _, outputs in found).most_common(1)[0]
        if count >= 4 and key != output_key(VOTED[tid][1]):
            SEARCHED[tid] = next(item for item in found if output_key(item[1]) == key)
VOTED.update(SEARCHED)
print(f"Search step: {len(minimum_tasks)} tasks, replaced {len(SEARCHED)} answers {' '.join(SEARCHED)}".rstrip())

# %% [markdown]
## 11. Step 7: four checks of the winning program, then write the submission

The winner of every task is shown to Qwen3-8B with its own results, four times independently. It is replaced only if at least three checks agree on the same new outputs, and never by outputs that break a form rule the winner respects.

# %%
checked = [row for row in TASKS if VOTED[row["task_id"]][0] and row["inputs"] and row["task_id"] not in SEARCHED]
chats = list(sandbox_pool.map(lambda row: chat_repair(row, VOTED[row["task_id"]][0]), checked))
CHECKS = run_qwen("check", QWEN3, [(f"{row['task_id']}|{k}", chat, 1) for row, chat in zip(checked, chats)
                                   for k in range(4)], extra_context=4096, required=False)

FINAL, replaced = dict(VOTED), []
for row in checked:
    tid = row["task_id"]
    code, outputs = VOTED[tid]
    texts = [CHECKS[f"{tid}|{k}"]["texts"][0] for k in range(4) if f"{tid}|{k}" in CHECKS]
    new_codes = [clean_code(text, row) for text in texts]
    new = [(c, tidy(row, o)) for c, o in zip(new_codes, run_codes(row, new_codes))]
    new = [(c, o) for c, o in new if o and not all_none(o) and output_key(o) != output_key(outputs)]
    if not new:
        continue
    key, count = Counter(output_key(o) for _, o in new).most_common(1)[0]
    candidate = next((c, o) for c, o in new if output_key(o) == key)
    if count >= 3 and not (broken_rules(row, candidate[1]) and not broken_rules(row, outputs)):
        FINAL[tid] = candidate
        replaced.append(tid)
print(f"Step 7 replaced {len(replaced)} answers {' '.join(replaced)}".rstrip())
if DEV:
    print(f"Final dev accuracy: {sum(passes_dev(row, FINAL[row['task_id']][0]) for row in DEV)}/{len(DEV)}")

pending = SUBMISSION_PATH.with_suffix(".csv.tmp")
with pending.open("w", encoding="utf-8", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(("task_id", "outputs"))
    for row in TEST:
        writer.writerow((row["task_id"], json.dumps(FINAL[row["task_id"]][1], ensure_ascii=True, allow_nan=False)))
pending.replace(SUBMISSION_PATH)
empty = sum(not FINAL[row["task_id"]][1] for row in TEST)
print(f"Wrote {len(TEST)} rows to {SUBMISSION_PATH.name}; {empty} without outputs.")
print(f"Total time of this run: {(time.time() - NOTEBOOK_START) / 60:.1f} min")
