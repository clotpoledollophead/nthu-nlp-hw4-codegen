# %% [markdown]
# Code Generation (version 101: Coder-7B + Qwen3-8B + Qwen3.5-9B)

Three models write candidate programs, every candidate is executed in a sandbox, and the outputs vote (steps 1 to 6). Where the results of a task differ, Qwen3.5-9B then compares the winner with every other result, adds evidence from other sources, and reasons once more about the close cases (steps 7 to 12).

| Step | Model | What it does | Per task |
|---|---|---|---|
| 1 | Qwen2.5-Coder-7B-Instruct | 3 retrieved examples (in-context learning) + the task's call arguments | 2 × 20 programs |
| 2 | Qwen3-8B, thinking mode | reasons, then writes a program | 4 programs |
| 3 | Qwen3-8B | self-repair: sees what its own program returned and may fix it; uncertain tasks get a second round | 4 programs |
| 4 | Qwen3.5-9B, thinking mode | reasons, then writes a program; votes only where the answer is made of numbers or true/false values | 4 programs |
| 5 | – | execution voting; if at least 7 of the 8 reasoning programs agree, their answer is taken | 1 winner |
| 6 | Qwen3-8B | four independent checks of the winner; replaced only if at least 3 agree on the same new outputs | answer of version 87 |
| 7 | Qwen2.5-Coder-7B-Instruct | tells the short descriptions in the collection's own wording from the exact rewritten ones, by log-probabilities | 1 score |
| 8 | Qwen2.5-Coder-7B-Instruct | continues an ordinary Python file with eight solved tasks (for the short descriptions the other two models do so too, but only to propose results); for the short descriptions also five other beginnings without solved examples, only as evidence | 40 programs, 6 x 40 for a short description |
| 8b | Qwen3-8B and Qwen3.5-9B (thinking) | work out some calls by hand for the exact descriptions whose programs disagree; if several answers agree on a result that no program returns, they write and correct a general program until it returns this result; it is one more rival for step 9 | 8 answers, then 8 or more programs |
| 8c | Qwen3.5-9B and Qwen2.5-Coder-7B-Instruct | the first line of the function is written once more with neutral names, then Coder-7B writes programs for it (exact descriptions whose programs disagree); a result that at least a tenth of them return is one more rival for step 9 | 2 answers, then 40 programs |
| 9 | Qwen3.5-9B | names the reading rules that fit the difference between two results, then compares the answer of step 6 with every other result, on two of the calls where they differ, for a short description on up to four; for exact descriptions that tell of steps made one after another (it decides which ones do) it writes the steps down as a proof | 4 answers per pair |
| 9b | Qwen3.5-9B, thinking mode | for the descriptions that tell of steps: writes programs that find the result by trying every step | 8 programs |
| 10 | Qwen3.5-9B | reverse test for the exact descriptions: how likely is the given sentence after a typical program of each result? | 1 score per program |
| 11 | Qwen3.5-9B (thinking) | compares the two results once more if the other result still has a chance of 1 in 10 | 4 answers per pair |
| 12 | – | adds the evidence as log-odds, with smaller weights for the evidence that comes from the same model; the best other result replaces the answer if the odds are at least 3 : 1, and for a short description every kind of evidence has to agree; if at least 7 of the 8 programs of step 9b agree, their result is taken; a yes/no answer that is the same for every call gives way to a result that contains both | final answer |

Every task gets the same prompts. The test descriptions are used exactly as they are, and no prompt, rule or algorithm is written for a single task. The 37 reading rules of step 9 are general conventions; the model chooses the ones that fit. All three models are used for inference only; no gradients are computed. The fine-tuning experiments are described in the report (question 2).

Public leaderboard: 0.9650 for both files. The report is at the end of the notebook.

**Hardware:** developed and run on two RTX 3090 GPUs (24 GB, bf16). Qwen3-8B and Qwen3.5-9B run in vLLM with FP8 weights, Coder-7B in transformers with bf16 weights. The notebook has not been tested on Kaggle's T4 GPUs, which have no bf16.

**How the outputs were produced:** the notebook holds the answers of the three models (`SAVED_ANSWERS`), so running it as it is needs no GPU and takes about 13 minutes. Everything else (prompts, sandbox execution, voting, dev scores and the CSVs) is computed in the notebook. The saved answers were collected over several versions. Whenever a prompt changed, it was answered again, so every answer belongs to the prompt that this notebook builds. With `USE_SAVED_ANSWERS = False`, all steps run from scratch (about 13 hours on two GPUs), and sampling differences can change a few answers.

# %%
# Generative AI usage: this notebook (pipeline code, prompts and report) was written with help
# from Claude (Anthropic). The sandbox runner and data loading come from earlier versions of this notebook, which were
# also written with Claude's help. See section 5 of the report.
import os
import subprocess
import sys

# True: start from the saved model answers in the next code cell. No model and no GPU is needed, and both submission files
# come out exactly as submitted (about 13 minutes). False: the three models write every answer again (about 13 hours on two
# 24 GB GPUs; sampling is random, so a few answers will differ).
USE_SAVED_ANSWERS = True

# vLLM pins its own PyTorch, so it lives in a separate environment and is called as a worker process.
VLLM_PYTHON = os.environ.get("HW4_VLLM_PYTHON", "/kaggle/working/vllm_env/bin/python")
if os.environ.get("HW4_SKIP_INSTALL") != "1":  # set to 1 when the packages are already installed
    pip = [sys.executable, "-m", "pip", "install", "-q"]
    subprocess.run(pip + ["transformers==5.17.0", "accelerate==1.15.0", "wasi-python==0.1.6", "wasmtime==51.0.0", "uv"],
                   check=True)
    if not USE_SAVED_ANSWERS:  # vLLM is only needed when the models run
        env_dir = os.path.dirname(os.path.dirname(VLLM_PYTHON))
        subprocess.run([sys.executable, "-m", "uv", "venv", "--python", "3.12", env_dir], check=True)
        subprocess.run([sys.executable, "-m", "uv", "pip", "install", "--python", VLLM_PYTHON, "vllm==0.35.0"], check=True)

# %% [markdown]
## 0. Saved model answers

# %%
# The answers of the three models to every prompt of this notebook: a tar.xz archive with 44 files, written as base64 text.
# Of every answer it keeps the part that the notebook reads (the program, the probabilities or the final choice); the complete
# answers are in the GitHub repository. With USE_SAVED_ANSWERS = False this cell is not needed and can be deleted.
SAVED_ANSWERS = "@@SAVED_ANSWERS@@"

# %% [markdown]
## 1. Load the competition data

Only the competition files are used. Each test input is a Python tuple of positional arguments. The train and dev tasks have assertions instead, so their call arguments are read from the assertions; the expected values are used only to score dev.

# %%
import ast
import base64
import builtins
import csv
import gc
import io
import itertools
import json
import math
import random
import re
import shutil
import tarfile
import textwrap
import time
import warnings
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from wasi_python import run as run_in_sandbox

NOTEBOOK_START = time.time()
warnings.filterwarnings("ignore", category=SyntaxWarning)  # generated programs with unusual escape sequences
KAGGLE_INPUT = Path("/kaggle/input")
COMPETITION_SLUG = "nthu-nlp-2026-assignment-4-code-generation"
DATA_DIR = Path(os.environ.get("HW4_DATA_DIR", KAGGLE_INPUT / "competitions" / COMPETITION_SLUG))
if not DATA_DIR.is_dir():
    DATA_DIR = KAGGLE_INPUT / COMPETITION_SLUG
OUTPUT_DIR = Path(os.environ.get("HW4_OUTPUT_DIR", "/kaggle/working"))
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
SUBMISSION_PATH = OUTPUT_DIR / "submission.csv"
SMOKE_TEST = os.environ.get("HW4_SMOKE") == "1"  # a tiny end-to-end check on a few tasks

# Prompts that already have an answer in these files are not generated again, which also makes an interrupted run resumable.
# The saved answers come from the cell above, or from a folder with the same files (HW4_REUSE_DIR).
GENERATION_FILES = ["coder_2026.jsonl", "coder_2027.jsonl", "qwen3_out.jsonl", "repair1_out.jsonl", "repair2_out.jsonl",
                    "qwen35_out.jsonl", "check_out.jsonl", "plain_out.jsonl", "plain_qwen35_out.jsonl",
                    "plain_qwen3_out.jsonl", "plain_header_out.jsonl", "plain_page_out.jsonl",
                    "plain_recite_out.jsonl", "plain_middle_out.jsonl", "plain_cpp_out.jsonl",
                    "hand_qwen3_think_out.jsonl", "hand_qwen35_think_out.jsonl", "fit_qwen3_think_out.jsonl",
                    "fit_qwen35_think_out.jsonl", "mend1_q3_think_out.jsonl", "mend2_q3_think_out.jsonl",
                    "mend3_q3_think_out.jsonl", "mend1_q35_think_out.jsonl", "mend2_q35_think_out.jsonl",
                    "mend3_q35_think_out.jsonl",
                    "choose_names_out.jsonl", "names_coder_out.jsonl",
                    "choose_out.jsonl", "choose_steps_out.jsonl", "with_rules_out.jsonl", "by_steps_out.jsonl",
                    "every_step_think_out.jsonl",
                    "without_rules_out.jsonl", "reverse_out.jsonl", "think_out.jsonl", "last_line_out.jsonl",
                    "exact_think_out.jsonl", "shorten_out.jsonl", "precedent_q35_think_out.jsonl",
                    "precedent_last_line_out.jsonl", "order_rules_out.jsonl", "order_steps_out.jsonl",
                    "order_think_out.jsonl",
                    "wording_out.json"]
REUSE_DIR = os.environ.get("HW4_REUSE_DIR")
SAVED_MARK = OUTPUT_DIR / "saved_answers_used.txt"
if REUSE_DIR:
    for name in GENERATION_FILES:
        shutil.copyfile(Path(REUSE_DIR) / name, OUTPUT_DIR / name)
    SAVED_MARK.write_text(f"answers from {REUSE_DIR}\n")
    print("Reusing saved model answers:", ", ".join(GENERATION_FILES))
elif USE_SAVED_ANSWERS:
    with tarfile.open(fileobj=io.BytesIO(base64.b64decode(SAVED_ANSWERS)), mode="r:xz") as archive:
        for name in GENERATION_FILES:
            (OUTPUT_DIR / name).write_bytes(archive.extractfile(name).read())
    SAVED_MARK.write_text("answers from the notebook\n")
    print(f"Using the saved model answers in this notebook ({len(GENERATION_FILES)} files).")
else:  # a folder with saved answers would leave nothing to generate
    assert not SAVED_MARK.exists(), f"{OUTPUT_DIR} still holds saved answers; choose an empty folder (HW4_OUTPUT_DIR)."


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

The task descriptions are used exactly as they come in the data files. No text of ours is written for a single task or type of task.

# %%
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
    """Steps 2 and 4: the same prompt for both thinking models."""
    return [{"role": "user", "content": with_calls(row) + "\n\n" + QWEN3_TASK.format(entry=row["entry_point"])}]


def chat_repair(row, code):
    """Steps 3 and 6: the program followed by what it returned on the listed calls."""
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

The worker below serves both thinking models, Qwen3-8B and Qwen3.5-9B. It generates in two phases. Phase 1 is the reasoning, up to 6,144 tokens. Phase 2 is the answer, up to 1,024 tokens. If the reasoning hits its limit, one sentence closes it so that an answer is always written. One worker runs per GPU.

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
        size = max(64, 512 // rows[0]["n"])
        for start in range(0, len(rows), size):
            chunk = rows[start:start + size]
            prompts = [tokenizer.apply_chat_template(row["messages"], tokenize=True, add_generation_prompt=True,
                                                     enable_thinking=True) for row in chunk]
            prompts = [list(p["input_ids"]) if hasattr(p, "keys") else list(p) for p in prompts]
            thoughts = llm.generate([TokensPrompt(prompt_token_ids=p) for p in prompts],
                                    [SamplingParams(n=row["n"], max_tokens=row.get("think", THINK), stop_token_ids=[end], **sampling)
                                     for row in chunk], use_tqdm=False)
            second, owner = [], []
            for index, result in enumerate(thoughts):
                for sample in result.outputs:
                    cut, ids = sample.finish_reason == "length", list(sample.token_ids)
                    if ids and ids[-1] == end:
                        ids = ids[:-1]
                    second.append(TokensPrompt(prompt_token_ids=prompts[index] + ids + (out_of_budget if cut else close)))
                    owner.append((index, cut))
            answers = llm.generate(second, [SamplingParams(n=1, max_tokens=chunk[index].get("answer", ANSWER), **sampling)
                                            for index, _ in owner], use_tqdm=False)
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
    """prompts: list of (id, messages, n) or (id, messages, n, {"think": tokens, "answer": tokens}). Returns {id: record}. A
    prompt without an answer is an error if required;
    otherwise it is reported, and the step that asked keeps the program it has."""
    target = OUTPUT_DIR / f"{name}_out.jsonl"
    done = {record["id"] for record in read_jsonl(target)} if target.exists() else set()
    todo = [prompt for prompt in prompts if prompt[0] not in done]
    print(f"{name}: {len(todo)} of {len(prompts)} prompts to generate")
    visible = os.environ.get("CUDA_VISIBLE_DEVICES")
    gpus = visible.split(",") if visible else [str(i) for i in range(torch.cuda.device_count())]
    if todo and gpus:
        source = OUTPUT_DIR / f"{name}_in.jsonl"
        source.write_text("".join(json.dumps({"id": i, "messages": m, "n": n, **(limits[0] if limits else {})}) + "\n"
                                  for i, m, n, *limits in todo))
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


QWEN3_CODES = QWEN3_FIRST = first_answers("qwen3", QWEN3)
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
## 8. Step 5: vote

Each 7B program has 1 vote and each repaired Qwen3-8B program has 10. Candidates are grouped by the exact JSON of all their outputs. The vote does not look at the wording of a task.

Qwen3.5-9B is the stronger reasoner, but in our comparison it misread the requested output form more often. So its programs (10 votes each) take part only if the leading answer consists of numbers, true/false values or lists of them, and only with outputs of exactly the same structure. They can change values, never the form.

**Agreement of the reasoning models.** If at least 7 of the 8 reasoning programs (four from Qwen3-8B before self-repair, four from Qwen3.5-9B) give the same outputs, that answer is taken. The rule and its threshold were fixed before they were tested on 98 training tasks with new samples: among the 14 tasks where such an agreement contradicted the 7B model's majority, the reasoning models were right 7 times, the 7B model twice, and neither 5 times.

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


def reasoning_agreement(row):
    """The answer that at least 7 of the 8 reasoning programs (Qwen3-8B before self-repair, Qwen3.5-9B) give, or None."""
    codes = QWEN3_FIRST[row["task_id"]] + QWEN35_CODES[row["task_id"]]
    found = [(code, o) for code, o in zip(codes, run_codes(row, codes)) if o and not all_none(o)]
    if not found:
        return None
    key, count = Counter(output_key(o) for _, o in found).most_common(1)[0]
    winner = next(item for item in found if output_key(item[1]) == key)
    return winner if count >= 7 else None


VOTED, stats, number_tasks, agreed_tasks = {}, Counter(), 0, []
for row in TASKS:
    tid = row["task_id"]
    coder, qwen3, qwen35 = CODER_CODES[tid], QWEN3_CODES[tid], QWEN35_CODES[tid]
    codes = coder + qwen3 + qwen35
    weights = [1] * len(coder) + [10] * (len(qwen3) + len(qwen35))
    outputs = run_codes(row, codes)
    n = len(coder) + len(qwen3)
    leader = vote(outputs[:n], weights)
    form = [structure(value) for value in outputs[leader]] if leader is not None else [None]
    joins = None not in form  # numbers, true/false values or lists of them
    for index in range(n, len(codes)):
        if not joins or [structure(value) for value in outputs[index]] != form:
            outputs[index] = []
    number_tasks += joins
    winner = vote(outputs, weights)
    VOTED[tid] = (codes[winner], outputs[winner]) if winner is not None else ("", [])
    agreed = reasoning_agreement(row)
    if agreed and output_key(agreed[1]) != output_key(VOTED[tid][1]):
        VOTED[tid] = agreed
        agreed_tasks.append(tid)
    if tid in DEV_IDS:
        for label, start, stop in (("7B in-context (40)", 0, len(coder)), ("Qwen3-8B (4)", len(coder), n),
                                   ("7B + Qwen3-8B", 0, n), ("all three models", 0, len(codes))):
            index = vote(outputs[start:stop], weights[start:stop])
            stats[label] += index is not None and passes_dev(row, codes[start + index])
        stats["at least one correct candidate"] += any(passes_dev(row, code) for code in dict.fromkeys(codes))
print(f"Qwen3.5-9B took part in {number_tasks} of {len(TASKS)} tasks")
print(f"The reasoning models' agreement replaced {len(agreed_tasks)} answers {' '.join(agreed_tasks)}".rstrip())
for label, correct in stats.items():
    print(f"dev, {label}: {correct}/{len(DEV)}")

# %% [markdown]
## 9. Step 6: four checks of the winning program (answers of version 87)

The winner of every task is shown to Qwen3-8B with its own results, four times independently. It is replaced only if at least three checks agree on the same new outputs.

# %%
checked = [row for row in TASKS if VOTED[row["task_id"]][0] and row["inputs"]]
chats = list(sandbox_pool.map(lambda row: chat_repair(row, VOTED[row["task_id"]][0]), checked))
CHECKS = run_qwen("check", QWEN3, [(f"{row['task_id']}|{k}", chat, 1) for row, chat in zip(checked, chats)
                                   for k in range(4)], extra_context=4096, required=False)

FINAL, replaced = dict(VOTED), []
for row in checked:
    tid = row["task_id"]
    code, outputs = VOTED[tid]
    texts = [CHECKS[f"{tid}|{k}"]["texts"][0] for k in range(4) if f"{tid}|{k}" in CHECKS]
    new_codes = [clean_code(text, row) for text in texts]
    new = [(c, o) for c, o in zip(new_codes, run_codes(row, new_codes))
           if o and not all_none(o) and output_key(o) != output_key(outputs)]
    if not new:
        continue
    key, count = Counter(output_key(o) for _, o in new).most_common(1)[0]
    if count >= 3:
        FINAL[tid] = next((c, o) for c, o in new if output_key(o) == key)
        replaced.append(tid)
print(f"Step 6 replaced {len(replaced)} answers {' '.join(replaced)}".rstrip())
if DEV:
    print(f"Final dev accuracy: {sum(passes_dev(row, FINAL[row['task_id']][0]) for row in DEV)}/{len(DEV)}")


def write_submission(path, answers):
    pending = path.with_suffix(".csv.tmp")
    with pending.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(("task_id", "outputs"))
        for row in TEST:
            writer.writerow((row["task_id"], json.dumps(answers[row["task_id"]], ensure_ascii=True, allow_nan=False)))
    pending.replace(path)
    empty = sum(not answers[row["task_id"]] for row in TEST)
    print(f"Wrote {len(TEST)} rows to {path.name}; {empty} without outputs.")


write_submission(OUTPUT_DIR / "submission_v87.csv", {row["task_id"]: FINAL[row["task_id"]][1] for row in TEST})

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
## 11. Step 8: plain completions

The chat models of steps 1 to 4 answer as assistants: they write careful programs and settle open points in their own way. Here Coder-7B only continues an ordinary Python file: eight similar solved tasks (task, function, calls, the author's own code), then the header of the new task. No chat, no instructions. Such a continuation shows the habits of the people who wrote this collection. The text is built in the same way for every task; 40 continuations per task. For the descriptions in the collection's own wording, Qwen3-8B and Qwen3.5-9B continue the same files too: there the open points are settled by habit, and a second and a third writer bring up results that no other program gives.

The worker below also serves the later steps.

# %%
COMPARE_WORKER = r'''
# Generative AI usage: written with help from Claude (Anthropic).
"""Generation without hidden reasoning. "plain": continuations of a Python file. "answers": chat answers. "programs": 40 of them.
"verdicts": chat answers that end with "Correct: ..." and the probabilities of the four verdicts at this place. "reverse": log-probability of a
given text after a prompt. "long plain": continuations of a page with two programs. "choices": an own answer that stopped before its last line, with "Answer:" added; the probabilities of A and B."""
import json, math, re, sys
from pathlib import Path

LINE = re.compile(r"(?im)^\W*correct\W*(?:result\W*)?(A|B|both|neither|none)\W*$")


def main():
    source, target, kind, hub, revision = sys.argv[1:]
    done = {json.loads(line)["id"] for line in open(target)} if Path(target).exists() else set()
    rows = [row for row in map(json.loads, open(source)) if row["id"] not in done]
    if not rows:
        return
    from vllm import LLM, SamplingParams
    from vllm.inputs import TokensPrompt
    size = dict(max_model_len=4096, max_num_batched_tokens=4096, max_num_seqs=32, gpu_memory_utilization=0.75,
                enable_prefix_caching=False) if kind == "reverse" else dict(max_model_len=8192, gpu_memory_utilization=0.90,
                                                                            enable_prefix_caching=True)
    if "Coder" not in hub:
        size["quantization"] = "fp8"
    if "Qwen3.5" in hub:  # it can also read images
        size["limit_mm_per_prompt"] = {"image": 0, "video": 0}
    llm = LLM(model=hub, revision=revision, tokenizer_revision=revision, dtype="bfloat16", seed=2026, **size)
    tokenizer = llm.get_tokenizer()
    names = {tokenizer.encode(form, add_special_tokens=False)[0]: word.lower()
             for word in ("A", "B", "both", "Both", "neither", "Neither") for form in (word, " " + word)}

    def chat(row):
        ids = tokenizer.apply_chat_template(row["messages"], tokenize=True, add_generation_prompt=True, enable_thinking=False)
        return list(ids["input_ids"]) if hasattr(ids, "keys") else list(ids)

    def encode(text):
        return tokenizer.encode(text, add_special_tokens=False)

    with open(target, "a") as file:
        batch = 64 if kind in ("plain", "long plain", "programs") else 512
        for start in range(0, len(rows), batch):
            chunk = rows[start:start + batch]
            if kind == "reverse":
                pairs = [(encode(row["prefix"]), encode(row["target"])) for row in chunk]
                pairs = [(a[-(4090 - len(b)):], b) for a, b in pairs]
                results = llm.generate([TokensPrompt(prompt_token_ids=a + b) for a, b in pairs],
                                       SamplingParams(max_tokens=1, temperature=0.0, prompt_logprobs=1), use_tqdm=False)
                records = [{"id": row["id"], "ll": sum(result.prompt_logprobs[len(a) + i][token].logprob
                                                       for i, token in enumerate(b))}
                           for row, (a, b), result in zip(chunk, pairs, results)]
            elif kind == "choices":
                prompts = [TokensPrompt(prompt_token_ids=(chat(row) + encode(row["text"].rstrip() + "\n\nAnswer:"))[-8100:])
                           for row in chunk]
                records = []
                for row, result in zip(chunk, llm.generate(prompts, SamplingParams(temperature=0.0, max_tokens=1, logprobs=20),
                                                           use_tqdm=False)):
                    p = {"a": 0.0, "b": 0.0}
                    for token, info in result.outputs[0].logprobs[0].items():
                        if names.get(token) in p:
                            p[names[token]] += math.exp(info.logprob)
                    records.append({"id": row["id"], "p": p})
            else:
                prompts = [encode(row["prefix"]) if "prefix" in row else chat(row) for row in chunk]
                sampling = {"plain": SamplingParams(n=40, temperature=0.8, top_p=0.95, max_tokens=512, stop=[
                                "\n# Task:", "\nprint(", "\nassert ", "\nif __name__"]),
                            "long plain": SamplingParams(n=40, temperature=0.8, top_p=0.95, max_tokens=900, stop=[
                                "\n## Exercise", "\n## Solution in Java", "\n## Explanation"]),
                            "answers": SamplingParams(n=2, temperature=0.6, top_p=0.95, max_tokens=400),
                            "programs": SamplingParams(n=40, temperature=0.8, top_p=0.95, max_tokens=1000),
                            "verdicts": SamplingParams(n=2, temperature=0.7, top_p=0.8, top_k=20, max_tokens=900),
                            "long verdicts": SamplingParams(n=2, temperature=0.7, top_p=0.8, top_k=20, max_tokens=2000)}[kind]
                results = llm.generate([TokensPrompt(prompt_token_ids=p) for p in prompts], sampling, use_tqdm=False)
                records = [{"id": row["id"], "texts": [sample.text for sample in result.outputs]}
                           for row, result in zip(chunk, results)]
                if kind.endswith("verdicts"):  # the text up to the verdict word, or with the line added if the answer was cut
                    second = []
                    for prompt, record in zip(prompts, records):
                        for text in record["texts"]:
                            hit = list(LINE.finditer(text))
                            text = text[:hit[-1].start(1)].rstrip() if hit else text.rstrip() + "\n\nCorrect:"
                            second.append(TokensPrompt(prompt_token_ids=(prompt + encode(text))[-8100:]))
                    tops = iter(llm.generate(second, SamplingParams(temperature=0.0, max_tokens=1, logprobs=20), use_tqdm=False))
                    for record in records:
                        record["p"] = []
                        for _ in record["texts"]:
                            p = {"a": 0.0, "b": 0.0, "both": 0.0, "neither": 0.0}
                            for token, info in next(tops).outputs[0].logprobs[0].items():
                                if token in names:
                                    p[names[token]] += math.exp(info.logprob)
                            record["p"].append(p)
            for record in records:
                file.write(json.dumps(record) + "\n")
            file.flush()


if __name__ == "__main__":
    main()
'''
(OUTPUT_DIR / "compare_worker.py").write_text(COMPARE_WORKER)


def run_compare(name, kind, prompts, model=QWEN35):
    """prompts: {id: messages, or a text for "(long) plain", or (prefix, target) for "reverse", or (messages, text) for "choices"}.
    Returns {id: record}."""
    target = OUTPUT_DIR / f"{name}_out.jsonl"
    done = {record["id"] for record in read_jsonl(target)} if target.exists() else set()
    todo = {i: prompt for i, prompt in prompts.items() if i not in done}
    print(f"{name}: {len(todo)} of {len(prompts)} prompts to run")
    if todo:
        source = OUTPUT_DIR / f"{name}_in.jsonl"
        form = {"plain": lambda x: {"prefix": x}, "long plain": lambda x: {"prefix": x},
                "reverse": lambda x: {"prefix": x[0], "target": x[1]},
                "choices": lambda x: {"messages": x[0], "text": x[1]}}
        form = form.get(kind, lambda x: {"messages": x})
        source.write_text("".join(json.dumps({"id": i, **form(prompt)}) + "\n" for i, prompt in todo.items()))
        with (OUTPUT_DIR / f"{name}.log").open("w") as log:
            subprocess.run([VLLM_PYTHON, str(OUTPUT_DIR / "compare_worker.py"), str(source), str(target), kind, *model],
                           check=True, stdout=log, stderr=subprocess.STDOUT)
    records = {record["id"]: record for record in read_jsonl(target)}
    assert all(i in records for i in prompts), f"{name}: answers are missing"
    return records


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


def call_texts(row):
    return [row["entry_point"] + (source[:-2] + ")" if source.endswith(",)") else source) for source in row["inputs"]]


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


def plain_codes(name, model, rows):
    """40 continuations per task, each cut where the file would go on with the next task."""
    records = run_compare(name, "plain", {row["task_id"]: plain_prompt(row) for row in rows}, model)
    return {row["task_id"]: [add_imports(re.split(r"\n(?:# (?:Task|Function|Call):|\x60{3})", text)[0].strip("\n"))
                             for text in records[row["task_id"]]["texts"]] for row in rows}


PLAIN_CODES = plain_codes("plain", CODER_VLLM, TEST)
OWN_ROWS = [row for row in TEST if row["task_id"] in OWN_WORDING]
OTHER_PLAIN = {name: plain_codes(f"plain_{name}", model, OWN_ROWS) for name, model in (("qwen35", QWEN35), ("qwen3", QWEN3))}

# %% [markdown]
**Five more ways to recall a program.** Many short descriptions read like exercises of a programming tutorial. What their author meant (a constant, what comes back if nothing is found, an unusual definition) is a habit of such pages rather than of the solved examples above. So for the short descriptions Coder-7B also continues five other beginnings, 40 programs each:

1. `header`: a program file with the problem in its comments, up to the first line of the function;
2. `page`: an exercise page that ends where the solution begins;
3. `recite`: the same page with "Explanation" before the solution, so the model first writes what such a page would say (recitation-augmented generation, Sun et al., 2023);
4. `middle`: a file in which only the body of the function is missing, between its first line and the calls (fill-in-the-middle);
5. `cpp`: an exercise page with the solution first in C++, where the type of the result has to be fixed, and then in Python.

The description is copied word for word. There are no solved examples, no results of calls and no names of web sites, and the text is the same for every task. These programs add no rivals. In step 12 the share of a result is the mean over the six forms, so a result that only one form happens to prefer counts less.

# %%
FENCE = "`" * 3


def signature_of(row):
    return row["prompt"].split("def ")[-1].split("\n")[0].strip().rstrip(":").strip()


def plain_calls(row):
    return [shorten(re.sub(r",\s*\)$", ")", call), 150) for call in call_texts(row)[:4]]


def exercise(row, title, name):
    calls = "".join(call + "\n" for call in plain_calls(row))
    return (f"# {title}\n\n## Exercise\n\n{description(row)}\n\n{name}: `{signature_of(row)}`\n\n"
            f"Calls:\n\n{FENCE}python\n{calls}{FENCE}\n\n")


def program_file(row):
    calls = "".join(f"# {call}\n" for call in plain_calls(row))
    return (f"# Python3 program for the following problem:\n# {description(row)}\n#\n{calls}\n"
            f"# Function to solve the problem\ndef {signature_of(row)}:\n")


def file_with_gap(row):
    calls = "".join(f"    print({call})\n" for call in plain_calls(row))
    return (f"<|fim_prefix|># Python3 program for the following problem:\n# {description(row)}\n\n"
            f"# Function to solve the problem\ndef {signature_of(row)}:\n"
            f"<|fim_suffix|>\n\n# Driver code\nif __name__ == \"__main__\":\n{calls}<|fim_middle|>")


PAGE_TITLE, CPP_TITLE = "Python exercises with solutions", "Programming exercises with solutions in C++ and Python"
RECALL_FORMS = {
    "header": program_file,
    "page": lambda row: exercise(row, PAGE_TITLE, "Function") + f"## Solution\n\n{FENCE}python\n",
    "recite": lambda row: exercise(row, PAGE_TITLE, "Function") + "## Explanation\n\n",
    "middle": file_with_gap,
    "cpp": lambda row: exercise(row, CPP_TITLE, "Python function") + f"## Solution in C++\n\n{FENCE}cpp\n"}


def recalled_program(form, row, text):
    """The program in a continuation, with the first line of the function where the prompt already gave it."""
    if form in ("recite", "cpp"):
        text = text.partition(f"{FENCE}python\n")[2]
    if form in ("header", "middle"):
        text = f"def {signature_of(row)}:\n" + text
    if form == "middle":
        text = re.split(r"<\||\n# Driver|\nif __name__", text)[0]
    return add_imports(text.split("\n" + FENCE)[0].strip("\n"))


RECALLED = {row["task_id"]: [] for row in OWN_ROWS}  # task id -> the programs of every form
for form, make in RECALL_FORMS.items():
    records = run_compare(f"plain_{form}", "long plain" if form == "cpp" else "plain",
                          {row["task_id"]: make(row) for row in OWN_ROWS}, CODER_VLLM)
    for row in OWN_ROWS:
        RECALLED[row["task_id"]].append([recalled_program(form, row, text) for text in records[row["task_id"]]["texts"]])

# %% [markdown]
## 12. The other results of a task

A vote only counts programs. Steps 8b to 12 look at the test tasks whose programs return different results. A result is a rival of step 6's answer if at least one reasoning program returns it, or at least a tenth of Coder-7B's chat programs or of one model's plain completions (at most six rivals per task).

# %%
HAND_CODES = {}  # task id -> programs that return a result worked out by hand (step 8b)
HAND_TWICE = {}  # task id -> results that at least two answers by hand give (step 8b)
NAME_CODES = {}  # task id -> programs for the header with neutral names (step 8c)


def rivals(row):
    """The other results of a task that count as rivals of the answer of step 6, most supported first, and the programs of
    every result."""
    tid, support, strong, programs, first = row["task_id"], Counter(), set(), {}, {}
    sources = [("reasoning", QWEN3_CODES[tid]), ("reasoning", QWEN3_FIRST[tid]), ("reasoning", QWEN35_CODES[tid]),
               ("7B chat", CODER_CODES[tid]), ("7B plain", PLAIN_CODES[tid]), ("reasoning", HAND_CODES.get(tid, []))]
    sources += [(f"{name} plain", codes[tid]) for name, codes in OTHER_PLAIN.items() if tid in codes]
    for source, codes in sources:
        for code, outputs in zip(codes, run_codes(row, codes)):
            if outputs and not all_none(outputs):
                key = answer_key(outputs)
                programs.setdefault(key, []).append(code)
                first.setdefault(key, outputs)
        for key, share in shares(run_codes(row, codes)).items():
            support[key] += share
            if source == "reasoning" or share >= 0.1 or key in HAND_TWICE.get(tid, ()):
                strong.add(key)
    answer = answer_key(FINAL[tid][1])
    keys = [key for key, _ in support.most_common() if key in strong and key != answer][:6]
    known, more = set(programs), run_codes(row, NAME_CODES.get(tid, []))  # step 8c: at most two more results
    for code, outputs in zip(NAME_CODES.get(tid, []), more):
        if outputs and not all_none(outputs) and answer_key(outputs) not in known:  # known results keep their programs
            programs.setdefault(answer_key(outputs), []).append(code)
            first.setdefault(answer_key(outputs), outputs)
    keys += [key for key, share in sorted(shares(more).items(), key=lambda item: -item[1])
             if share >= 0.1 and key != answer and key not in keys][:2]
    return [(key, first[key]) for key in keys], programs


def python_form(row, code, index):
    """What a program returns for one call, written as Python writes it. None if it fails."""
    payload = json.dumps([code, row["entry_point"], [row["inputs"][index]]])
    lines = (run_in_sandbox(["-c", CALL_RUNNER, payload], **LARGE_LIMITS).stdout or "{}").splitlines()
    return json.loads(lines[0]).get("ok") if lines else None


def shown_calls(row):
    """The calls of a task, without the comma that ends a Python tuple."""
    return [row["entry_point"] + re.sub(r",\s*\)$", ")", source.strip()) for source in row["inputs"]]


def short(text, limit=300):
    return text if len(text) <= limit else text[:limit * 2 // 3] + " ... " + text[-limit // 3:]


def bracket_kinds(value, depth=0, found=None):
    """{depth: kinds of brackets there}. The values of a dictionary are one level deeper."""
    found = {} if found is None else found
    if isinstance(value, (list, tuple, set, frozenset, dict)):
        found.setdefault(depth, set()).add(type(value).__name__)
        for item in value.values() if isinstance(value, dict) else value:
            bracket_kinds(item, depth + 1, found)
    return found


def with_lists(value, depths, depth=0):
    """Tuples and sets at these depths become lists, sets in the order that the vote gives them."""
    if isinstance(value, dict):
        return {key: with_lists(item, depths, depth + 1) for key, item in value.items()}
    if not isinstance(value, (list, tuple, set, frozenset)) or (isinstance(value, (set, frozenset)) and depth not in depths):
        return value
    items = [with_lists(item, depths, depth + 1) for item in value]
    if isinstance(value, (set, frozenset)):
        return sorted(items, key=lambda item: json.dumps(item, default=str))
    return items if depth in depths else type(value)(items)


def same_brackets(texts):
    """The results of one call with the same kind of brackets at every depth, so that only differences that count stay visible:
    a tuple and a list with the same items are equal for the vote. Results that agree in this respect are not touched."""
    try:
        values = [ast.literal_eval(text) for text in texts]
        kinds = [bracket_kinds(value) for value in values]
        depths = {depth for depth in range(max(len(found) for found in kinds))
                  if len({frozenset(found[depth]) for found in kinds if depth in found}) > 1}
        return [repr(with_lists(value, depths)) for value in values] if depths else list(texts)
    except (ValueError, SyntaxError, TypeError, MemoryError, RecursionError):
        return list(texts)


def shortest(codes):
    return min(codes, key=lambda code: (len(code), code))


def make_pair(row, first, second):
    """Two results of a task, each given as (outputs, programs), in Python form for every call on which they differ."""
    calls = [i for i, (a, b) in enumerate(zip(first[0], second[0])) if answer_key([a]) != answer_key([b])]
    old, new = (dict(zip(calls, sandbox_pool.map(lambda i: python_form(row, code, i), calls)))
                for code in (shortest(first[1]), shortest(second[1])))
    return {"row": row, "outputs": second[0], "key": answer_key(second[0]), "old": old, "new": new,
            "codes": {"old": first[1], "new": second[1]}}


def rival_pairs(row):
    """One entry per rival: the answer of step 6 and the rival's result."""
    others, programs = rivals(row)
    answer = FINAL[row["task_id"]][1]
    return {f"{row['task_id']}|{number}": make_pair(row, (answer, programs[answer_key(answer)]), (outputs, programs[key]))
            for number, (key, outputs) in enumerate(others)}


def comparable(pairs):
    return {key: pair for key, pair in pairs.items()
            if pair["old"] and None not in [*pair["old"].values(), *pair["new"].values()]}


def all_pairs(rows):
    """The comparisons of all tasks that have an answer and at least one other result."""
    return comparable({key: pair for row in rows if FINAL[row["task_id"]][1] for key, pair in rival_pairs(row).items()})


EXACT_ROWS = [row for row in TEST if row["task_id"] not in OWN_WORDING]
SHORT_PAIRS, EXACT_PAIRS = all_pairs(OWN_ROWS), all_pairs(EXACT_ROWS)
print(f"{len(SHORT_PAIRS)} comparisons for {len({key.split('|')[0] for key in SHORT_PAIRS})} short descriptions, "
      f"{len(EXACT_PAIRS)} for {len({key.split('|')[0] for key in EXACT_PAIRS})} exact ones")

# %% [markdown]
## 13. Step 8b: results that no program returns yet

On some tasks all programs share one misreading, so the right result is not among their results and no comparison can find it. A model that works out one single call has to read the sentence again and cannot follow the pattern of a familiar program. So for the exact descriptions whose programs disagree:

1. Qwen3-8B and Qwen3.5-9B work out by hand what up to three calls return, the calls that tell the results of the programs apart (four answers each). They see only the description and the calls.
2. If at least two of the eight answers give the same result for all calls of the task and no program returns it, both models write a general program that understands the description in this way (four answers each).
3. A program that returns something else is shown to a model again, next to the values worked out by hand. The model finds the rule behind the smallest call and corrects the program (at most three rounds, two programs per round, two answers each).
4. The result becomes a rival only if an executed program returns it for every call. A program that contains the given values is not used.

Such a result is only one more rival for step 9. The answers by hand are no votes and no evidence: they are often wrong, and in our tests they did not tell right from wrong results better than the comparisons do. A result that at least two of them give becomes a rival even if fewer than a tenth of the programs return it. The short descriptions are left out, because there a rival also needs the support of Coder-7B's plain completions (step 12), which a result that no program has given cannot have.

# %%
BY_HAND = ("You work out by hand exactly what a Python function described in words returns. For each call, first decide what every "
           "part of the description means for this input, then find the exact return value (type, order, formatting). Do not write a "
           "program. Answer with one line per call, in the given order, exactly in the form\nCall 1: VALUE\nwhere VALUE is a Python "
           "literal. Write nothing after these lines.")

FIT = """Another reader worked out by hand, from the description alone, what these calls return:

{results}

These values may contain a mistake, but they show how this reader understands the description. Write a general function that follows the description and understands it in this way. Do not copy these values into the program and do not treat these calls as special cases."""

MEND = """Another reader worked out by hand, from the description alone, what these calls return. The program below was written to follow the same understanding, but it returns other values:

{code}

{results}

Take the smallest of these calls and find the rule by which the reader's value comes about: work through the description for this call step by step until every item of the value is explained, and check the rule with the other calls. Then go through the program for the same call, find the step at which it departs from this rule, and correct it, or write the program anew. The program has to be general: do not copy these values into it and do not treat these calls as special cases."""
LONGER = {"think": 10240, "answer": 1536}


def telling_calls(answer, pairs):
    """Up to three calls that tell the results of the programs apart, short ones first."""
    row, answer = pairs[0]["row"], json.loads(answer_key(answer))
    left = [{i for i, (a, b) in enumerate(zip(answer, json.loads(pair["key"]))) if answer_key([a]) != answer_key([b])}
            for pair in pairs]
    left = [calls for calls in left if calls]
    every, chosen = set().union(*left), []
    size = lambda i: (len(row["inputs"][i]) + len(json.dumps(answer[i])), i)
    while left and len(chosen) < 3:
        chosen.append(min(every - set(chosen), key=lambda i: (-sum(i in calls for calls in left), size(i))))
        left = [calls for calls in left if chosen[-1] not in calls]
    return sorted(chosen + sorted(every - set(chosen), key=size)[:max(0, 3 - len(chosen))])


def hand_prompt(row, calls):
    lines = [f"Call {number}: {shown_calls(row)[i]}" for number, i in enumerate(calls, 1)]
    return [{"role": "system", "content": BY_HAND},
            {"role": "user", "content": row["prompt"].rstrip() + "\n\n" + "\n".join(lines)}]


def hand_values(text, calls):
    """{number of the call: value in Python form} from the lines "Call 1: VALUE"."""
    values = {}
    for number, value in re.findall(r"(?m)^\W*Call (\d+)\W*?:[ \t]*(.+?)[ \t]*$", text):
        try:
            if 1 <= int(number) <= len(calls):
                values[calls[int(number) - 1]] = ast.literal_eval(value.strip("`* "))
        except (ValueError, SyntaxError, TypeError, MemoryError, RecursionError):
            continue
    return values


def as_output(value):
    """A Python value in the form in which the sandbox reports the results of the programs."""
    if isinstance(value, (set, frozenset)):
        return sorted((as_output(item) for item in value), key=lambda item: json.dumps(item, sort_keys=True))
    if isinstance(value, (list, tuple)):
        return [as_output(item) for item in value]
    if isinstance(value, dict):
        return {key if isinstance(key, str) else json.dumps(as_output(key)): as_output(item) for key, item in value.items()}
    return value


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


def complete_results(tid):
    """Results for all calls of a task that at least two of the eight answers by hand give: {result: [values, ...]}."""
    found = {}
    for values in HAND[tid]:
        if len(values) == len(DISPUTED[tid][0]["row"]["inputs"]):
            values = [values[i] for i in range(len(values))]
            found.setdefault(answer_key([as_output(value) for value in values]), []).append(values)
    return {key: same for key, same in found.items() if len(same) >= 2}


def new_results(tid):
    """At most two of these results that no program returns, as lists of the values in Python form."""
    known = [json.loads(key) for key in rivals(DISPUTED[tid][0]["row"])[1]] + [FINAL[tid][1]]
    new = []
    for same in sorted(complete_results(tid).values(), key=lambda same: -len(same)):
        outputs = [as_output(value) for value in same[0]]
        if not all_none(outputs) and not any(close(outputs, other) for other in known):
            new.append(same[0])
    return [values for values in new[:2] if len(repr(values)) < 1500]


def fit_prompt(row, values):
    results = "\n".join(f"{call} returns {value!r}" for call, value in zip(shown_calls(row), values))
    return [{"role": "user", "content": with_calls(row) + "\n\n" + FIT.format(results=results) + "\n\n"
                                        + QWEN3_TASK.format(entry=row["entry_point"])}]


def repair_prompt(row, values, code):
    """The program with the values worked out by hand and its own ones side by side."""
    lines = []
    for i, (call, value) in enumerate(zip(shown_calls(row), values)):
        seen = python_form(row, code, i)
        lines.append(f"{call}\n  the reader: {short(repr(value))}\n  the program: "
                     + ("an error, or no result in time" if seen is None else short(seen)))
    return [{"role": "user", "content": with_calls(row) + "\n\n" + MEND.format(code=fenced(code), results="\n".join(lines))
                                        + "\n\n" + QWEN3_TASK.format(entry=row["entry_point"])}]


def agreeing(row, values, code):
    """For each call: does the program return what was worked out by hand?"""
    outputs = run_codes(row, [code])[0] or [None] * len(values)
    return [close(output, as_output(value)) for output, value in zip(outputs, values)]


def copies_values(row, values, code):
    """Form check, the same for every task: does the program contain one of the longer values literally, or the arguments of two
    or more of the calls?"""
    text, constants, named = re.sub(r"\s", "", code), set(), 0
    if any(isinstance(value, (list, tuple, set, dict)) and len(value) > 2
           and re.sub(r"\s", "", repr(value))[1:-1] in text for value in values):
        return True
    for node in ast.walk(ast.parse(code)):
        if isinstance(node, (ast.Constant, ast.List, ast.Tuple, ast.Set, ast.Dict)):
            try:
                constants.add(repr(ast.literal_eval(node)))
            except (ValueError, TypeError):
                continue
    for source in row["inputs"]:
        try:
            arguments = [value for value in ast.literal_eval(source) if value not in (0, 1, 2, -1, "", None)]
        except (ValueError, SyntaxError, TypeError):
            continue
        named += bool(arguments) and all(repr(value) in constants for value in arguments)
    return named > 1


def usable(row, values, code):
    return all(agreeing(row, values, code)) and not copies_values(row, values, code)


def programs_in(record, row):
    return [code for text in record["texts"] if (code := clean_code(text, row))]


def repair(name, model, own, other):
    """Up to three rounds in which a model corrects programs until one returns the values worked out by hand: per round and
    result the two best programs that it has not seen yet and that return different results, two answers each. own: the
    programs of this model, other: those of the other model."""
    shown = {key: set() for key in own}
    for number in range(1, 4):
        prompts = {}
        for key, (row, values) in NEW_BY_HAND.items():
            if any(usable(row, values, code) for code in own[key]):
                continue
            for code in sorted(own[key][::-1] + other[key], key=lambda code: -sum(agreeing(row, values, code))):
                result = output_key(run_codes(row, [code])[0])
                if result not in shown[key] and sum(i.startswith(key + "|") for i in prompts) < 2:
                    shown[key].add(result)
                    prompts[f"{key}|{len(prompts)}"] = (key, code)
        if not prompts:
            break
        records = run_qwen(f"mend{number}_{name}_think", model, [(i, repair_prompt(*NEW_BY_HAND[key], code), 2, LONGER)
                                                                 for i, (key, code) in prompts.items()], 7168)
        for i, (key, _) in prompts.items():
            own[key] += programs_in(records[i], NEW_BY_HAND[key][0])


# 1. Both reasoning models work out the calls that tell the results of the programs apart.
DISPUTED = {}  # exact descriptions with different results: task id -> its comparisons
for key, pair in EXACT_PAIRS.items():
    DISPUTED.setdefault(key.split("|")[0], []).append(pair)
HAND_CALLS = {tid: telling_calls(FINAL[tid][1], pairs) for tid, pairs in DISPUTED.items()}
HAND = {tid: [] for tid in DISPUTED}
for name, model in (("hand_qwen3_think", QWEN3), ("hand_qwen35_think", QWEN35)):
    records = run_qwen(name, model, [(tid, hand_prompt(pairs[0]["row"], HAND_CALLS[tid]), 4)
                                     for tid, pairs in DISPUTED.items()], 1024)
    for tid in DISPUTED:
        HAND[tid] += [hand_values(text, HAND_CALLS[tid]) for text in records[tid]["texts"]]
HAND_TWICE.update({tid: set(complete_results(tid)) for tid in DISPUTED})
NEW_BY_HAND = {f"{tid}|{number}": (DISPUTED[tid][0]["row"], values)
               for tid in DISPUTED for number, values in enumerate(new_results(tid))}
print(f"{len(NEW_BY_HAND)} results by hand that no program returns, for {len({key.split('|')[0] for key in NEW_BY_HAND})} tasks")

# 2. Both write programs that follow the same understanding, and correct the ones that return something else.
WRITTEN = {}
for name, model in (("fit_qwen3_think", QWEN3), ("fit_qwen35_think", QWEN35)):
    records = run_qwen(name, model, [(key, fit_prompt(row, values), 4) for key, (row, values) in NEW_BY_HAND.items()], 2048)
    WRITTEN[name] = {key: programs_in(records[key], row) for key, (row, values) in NEW_BY_HAND.items()}
first_q3, first_q35 = ({key: list(codes) for key, codes in programs.items()} for programs in WRITTEN.values())
repair("q3", QWEN3, WRITTEN["fit_qwen3_think"], first_q35)
repair("q35", QWEN35, WRITTEN["fit_qwen35_think"], first_q3)

# 3. Only results that an executed program returns become rivals.
for key, (row, values) in NEW_BY_HAND.items():
    found = [code for programs in WRITTEN.values() for code in programs[key] if usable(row, values, code)]
    if found:
        HAND_CODES.setdefault(row["task_id"], []).extend(found)
print(f"{sum(map(len, HAND_CODES.values()))} programs return such a result, for {len(HAND_CODES)} tasks")
PAIRS = {**SHORT_PAIRS, **all_pairs(EXACT_ROWS)}
print(f"{len(PAIRS)} comparisons with the new results")

# %% [markdown]
## 13b. Step 8c: programs that do not see the original names

Sometimes the name of a function and its description disagree, and then the models trust the name. An example from the labelled tasks: the description asks for the nth polite number, the function is called `is_polite`, and every program returned True or False. So for the exact descriptions whose programs disagree, Qwen3.5-9B writes the first line of the function once more with neutral names (`solve(arg1, arg2)`; a parameter that the description mentions keeps its name), and Coder-7B writes 40 programs for this line. The description stays as it is. The code only checks that the new line is valid and has the same number of parameters; otherwise the task is left out.

These programs are no votes. A result that at least a tenth of them return is one more rival for step 9, at most two per task.

# %%
RENAME = """Write the first line of this function once more with neutral names, so that the names no longer say anything about the task: the function is called solve and the parameters arg1, arg2, ... in the same order. A parameter that the description mentions by its own name keeps this name. Leave the description as it is.

Answer with this one line only, for example
def solve(arg1, k):"""


def parameters(header):
    """Names of the parameters in a line like "def f(a, b):". None if it is not valid Python."""
    try:
        spec = ast.parse(header.strip() + "\n    pass").body[0].args
    except (SyntaxError, AttributeError, IndexError):
        return None
    return [arg.arg for arg in [*spec.posonlyargs, *spec.args, *spec.kwonlyargs, *filter(None, [spec.vararg, spec.kwarg])]]


def neutral_row(row, answers):
    """The task with the header that the model wrote. None if no answer has a valid line for the same parameters."""
    text, _, header = row["prompt"].rstrip("\n").rpartition("\n\nImplement this Python function:\n")
    old = parameters(header)
    for line in (line for answer in answers for line in re.findall(r"def solve\(.*\)\s*:", answer)):
        new = parameters(line)
        if old and new and len(new) == len(old) and all(name in (before, f"arg{number}")
                                                        for number, (before, name) in enumerate(zip(old, new), 1)):
            return dict(row, prompt=f"{text}\n\nImplement this Python function:\n{line}\n", entry_point="solve")
    return None


EXACT_DISPUTED = {tid: pairs[0]["row"] for tid, pairs in DISPUTED.items()}
HEADERS = run_compare("choose_names", "answers", {tid: [{"role": "user", "content": with_calls(row) + "\n\n" + RENAME}]
                                                  for tid, row in EXACT_DISPUTED.items()})
NEUTRAL = {tid: new for tid, row in EXACT_DISPUTED.items() if (new := neutral_row(row, HEADERS[tid]["texts"]))}
records = run_compare("names_coder", "programs", {
    tid: [{"role": "user", "content": with_calls(row) + "\n\n" + QWEN3_TASK.format(entry="solve")}]
    for tid, row in NEUTRAL.items()}, CODER_VLLM)
for tid, row in NEUTRAL.items():  # the function gets its own name back
    codes = [clean_code(text, row) for text in records[tid]["texts"]]
    codes = [clean_code(re.sub(r"\bsolve\b", EXACT_DISPUTED[tid]["entry_point"], code), EXACT_DISPUTED[tid]) for code in codes if code]
    NAME_CODES[tid] = [code for code in codes if code]
before = len(PAIRS)
PAIRS = {**SHORT_PAIRS, **all_pairs(EXACT_ROWS)}
print(f"{sum(map(len, NAME_CODES.values()))} programs for {len(NAME_CODES)} neutral headers: {len(PAIRS) - before} more comparisons")

# %% [markdown]
## 14. Step 9: the answer of step 6 against every other result

When the results differ, the description usually says which one is meant, so a model now reads the description together with two results: the answer of step 6 and one other result.

1. **Which rule decides?** In this collection many phrases have a fixed meaning ("till n" includes n, "the k-th element" counts from 1). The 37 rules below were written from the solved train and dev tasks, the usual conventions of such exercises and phrases that many of the descriptions share. Each one has an example with invented values; apart from everyday short lists such as [1, 2, 3], these values do not occur in the test calls. They are not chosen by hand for a task: Qwen3.5-9B sees the two results, says where they differ, quotes the phrase that decides this point and names at most two rules that speak about it.
2. **Comparison.** Qwen3.5-9B compares both results with the description, with the chosen rules in the prompt, and ends with "Correct: A", "B", "both" or "neither". The probabilities of these words are read at this place. The programs are not shown: with the programs in the prompt the judgements became much worse in our tests.
3. **How the exact descriptions were written.** The judge's texts showed two repeated misreadings. A call whose argument is not of the kind that the sentence names first was taken for a mistake of the caller, so the phrase that covers this very case was not applied. And the names of the function and its parameters were believed more than the sentence. So for the exact descriptions the prompt also says what is known about them: every phrase stands for something that the program does, all calls are ordinary calls, and a name that disagrees with the sentence does not count. This text is the same for every exact description. For the same reason the rule for named answers has a second text for them: a short sentence only names the answers ("even or odd"), and there the usual capital first letter is assumed, but an exact description spells such words as the function returns them, so the word is returned exactly as the sentence spells it.
4. **Proof by steps.** Some exact descriptions tell of steps that are made one after another (swaps, moves, items taken from the ends) and ask whether something can be reached, or for the fewest steps. Such a result is hard to judge by reading: in two test tasks the judge had accepted "not possible" although a few steps reach the goal. But it is easy to check once the steps are written down. So Qwen3.5-9B first says for every exact description whether it is of this kind (two answers, one "yes" is enough). For these descriptions the comparison then asks for the steps that reach each result, one per line, each one checked against the sentence. Steps that work are a proof. The slower look of step 11 gets the same text.

Both orders of the results are asked, with two answers each. The judge sees two of the calls on which the results differ: the two shortest ones, unless another rival of the task returns the same for both; then the first two that tell the rivals apart. Without this, two rivals that differ only on a longer call would get word for word the same comparison. For a short description the comparison shows the next shortest calls as well, up to four: the sentence leaves much open, and several results show better what kind of function each one is. For the exact descriptions more calls made the judge a little worse in our tests, so it stays at two there, as in the choice of the rules and in the slower look. Results are shown as Python writes them. Where one result has a tuple and the other one a list at the same place, both are shown as lists, because the scoring treats them alike.

# %%
RULES = [  # (name, rule, example from another task)
    ("yes/no",
     "\"Check\", \"whether\" or \"... or not\": the function returns True or False.",
     "\"check whether all characters are the same or not\" returns True or False."),
    ("named answers",
     "The sentence names the possible answers (positive or negative, even or odd): the word that applies is "
     "returned as text, with a capital first letter unless the sentence quotes it otherwise.",
     "\"tell whether a number is positive or negative\" returns 'Positive' or 'Negative'."),
    ("count",
     "\"Count\", \"number of\" or \"how many\": one number is returned.",
     "\"count the vowels\" of 'queue' gives 4."),
    ("count for each",
     "\"Count ... for each ...\": the result gives a number for each of them, not the counted things "
     "themselves.",
     "\"count the words for each length\" of ['to', 'be', 'or', 'not'] gives {2: 3, 3: 1}, not {2: ['to', 'be',"
     " 'or'], 3: ['not']}."),
    ("plural",
     "A plural (numbers, words, pairs, (a,b) tuples): a list of all of them is returned, even if there is only "
     "one.",
     "\"return the (name,age) tuples of the adults\" gives [('Ann', 30)], a list, even when only one person "
     "fits."),
    ("items or positions",
     "Items are asked for: the items themselves are returned, not their positions. Positions are returned only "
     "if the sentence asks for an index or a position.",
     "\"the even numbers\" of [3, 8, 5, 2] are [8, 2]; \"the indices of the even numbers\" are [1, 3]."),
    ("longest or largest part",
     "The longest, largest or maximum subsequence, subset or sublist, without the words list or string: its "
     "length, size or sum is returned, one number. If the sentence asks for the list or string itself, that "
     "part is returned.",
     "\"find the longest common subsequence\" of 'AGGT12', '12TXAYB' and '12XBA' gives 2; \"return the list "
     "whose sum is the highest\" gives the list."),
    ("changed copy",
     "The sentence speaks of changing something (sort, move, remove, replace, swap, reverse): the changed copy "
     "is returned, and everything that the sentence does not mention stays as it is, in its old order.",
     '"interchange the first and last element" of [7, 5, 6, 8, 8] gives [8, 5, 6, 8, 7]; "move all zeroes to the end" keeps the order of the others.'),
    ("add a collection",
     "A list or tuple is added to, joined with or merged into another one: its items follow one by one, in "
     "their order, behind the items of the other, in one flat collection.",
     "adding the tuple ('x', 'y') to the list ['a', 'b', 'c'] gives ['a', 'b', 'c', 'x', 'y'], not ['a', 'b', 'c', ('x', 'y')]."),
    ("position by position",
     "An operation on two or more lists or tuples, or on similar or corresponding positions: first items "
     "together, second items together, and so on. A list of tuples stays a list of tuples of the same shape.",
     'the element-wise modulo of (11, 9, 13) and (4, 5, 6) is (3, 4, 1); adding [(1, 6), (2, 9)] and [(8, 2), (3, 7)] position by position gives [(9, 8), (5, 16)].'),
    ("one result per item",
     "\"Each\", \"every\", \"individually\", \"using map\" or \"using lambda\": one result per item, in the "
     "order of the items; the items are not joined and not added up.",
     "\"cube each number individually\" of [1, 2, 3] gives [1, 8, 27]; for three items there are three results."),
    ("any choice",
     "The sentence does not say which one, which position or which direction is meant (one of two, either, any,"
     " another): it is enough that one choice fits.",
     '"check if one number divides another" is True for (7, 21) and also for (21, 7).'),
    ("pairs",
     "Pairs of items are counted or listed: every pair of positions counts once, the order inside the pair does"
     " not matter, and equal values at different positions are different items.",
     '[3, 3, 3, 3] has 6 pairs with the sum 6.'),
    ("neighbours",
     "Adjacent or consecutive items: one result per neighbouring pair, one fewer than there are items.",
     'the consecutive pairs of [6, 31, 8, 27] are (6, 31), (31, 8), (8, 27).'),
    ("contiguous part",
     "A sublist, subarray or substring is a contiguous part: its items stand side by side.",
     "[2, 4] is a sublist of [1, 2, 4]; [1, 4] is not."),
    ("duplicates",
     "Several items can give the same result: results are listed in the order in which they arise. If "
     "duplicates are to be kept, equal results are listed as often as they arise.",
     "the letters of 'noon' with duplicates kept are ['n', 'o', 'o', 'n']."),
    ("separated values",
     "Things that are described by what separates them (such as comma-separated values): the parts that you get"
     " by splitting the text there, as a list of strings.",
     "the comma-separated values of '7,12,x' are ['7', '12', 'x'], not one text with commas."),
    ("range",
     "A range \"between a and b\", \"from a to b\", \"within\", \"up to n\" or \"till n\": both ends belong to "
     "it.",
     "the perfect squares between 1 and 25 are 1, 4, 9, 16, 25."),
    ("limits",
     "A smallest or largest allowed value is given as a limit: the limit itself is still allowed.",
     "with a minimal height of 6.0 a height of 6.0 is accepted."),
    ("k-th item",
     "The k-th item or a given position in a list or string: counting starts at 1.",
     "removing the 3rd element of [1, 1, 2, 3, 4] gives [1, 1, 3, 4]."),
    ("n-th column",
     "The n-th column or n-th place of each tuple, row or record: counting starts at 0, column 0 is the first "
     "one.",
     "column 2 of the rows ('a', 'b', 'c') and ('p', 'q', 'r') is 'c' and 'r'."),
    ("index returned",
     "The index of an item in a list or string is returned: it counts from 0, as in Python.",
     "the index of the smallest item of [4, 1, 7] is 1."),
    ("index in a sequence",
     "The n-th number of a mathematical sequence, or the index of a number in such a sequence: counting starts "
     "at 1, unless the usual definition starts with a term number 0.",
     "in the squares 1, 4, 9, 16 the number 9 has the index 3."),
    ("number of steps",
     "The number of operations (swaps, steps, additions, rotations, moves) counts the operations themselves, "
     "not the items or terms that take part. It is 0 if nothing has to be done.",
     "to reach 1 from 8 by halving takes 3 steps (8, 4, 2, 1 are four numbers), and from 1 it takes 0 steps."),
    ("until nothing is left",
     "A process removes or takes items again and again: it goes on until nothing is left, and every round "
     "counts, the last one too.",
     'taking the smallest item out of [9, 4, 6] again and again gives 4, 6, 9.'),
    ("named order",
     "The sentence names an order: it is followed exactly. If it names none, sorting is ascending.",
     '"sorted by the second value, from high to low" of [(\'p\', 4), (\'q\', 9)] gives [(\'q\', 9), (\'p\', 4)].'),
    ("n largest",
     "The n largest, highest or most expensive ones: they are listed with the largest first. The n smallest "
     "ones: with the smallest first.",
     "the 2 largest numbers of [4, 9, 1, 7] are [9, 7]."),
    ("not rounded",
     "A quotient, an average, an area or another real result: it is not rounded unless the sentence asks for "
     "it, and a division gives a float.",
     "dividing [4, 5, 6] by [1, 2, 3] gives [4.0, 2.5, 2.0]."),
    ("distinct values",
     "\"Unique\" or \"non-repeated\" numbers in a sum or product: the distinct values, each taken once. A value"
     " that occurs twice still counts once.",
     "the product of the unique numbers of [1, 2, 3, 1] is 1 * 2 * 3 = 6."),
    ("named kind of number",
     "A named kind of number, sequence, sieve or formula: its standard mathematical definition holds.",
     "the nth Bell number counts the partitions of a set with n members: 1, 1, 2, 5, 15, ..."),
    ("written format",
     "A format is written with names or brackets: it is literal, with the values in place of the names.",
     "for a=1, b=2, c=3 the format {a:(b,c)} is {1: (2, 3)}, not {'a': (2, 3)}."),
    ("string representation",
     "The \"string representation\" of a list, tuple, dictionary or set: the text that str() gives for it.",
     "the string representation of {1: 'x'} is \"{1: 'x'}\"."),
    ("special case",
     "The sentence names a special argument or case (empty, single, standalone, none, impossible): this case "
     "has its own result, also when the argument itself is of that kind.",
     "\"the total of a list, where a bare number is its own total\": f([3, 4]) is 7 and f(7) is 7."),
    ("unchanged result",
     "The function always does something: a reading in which it hands back its argument unchanged for all of "
     "the calls, or gives the same answer for all of them, is wrong.",
     "\"list the words of each sentence\" returns a list of words for every sentence, not the sentences as they"
     " were."),
    ("every part counts",
     "Every phrase of the description and every argument of the calls has an effect on the result: a reading "
     "that ignores one of them is wrong.",
     "in \"the words in input order, longest first\" both parts count: longest first, and words of equal length"
     " in input order; a function f(n, total) uses the total that it is given."),
    ("top-level items",
     "An item or element of a list is what stands at its top level: an inner list or tuple is one item.",
     "the elements of [[1, 2], [3]] are [1, 2] and [3]; 1 is not one of them."),
    ("number as text",
     "A number is returned as a text: a whole number is written without a decimal point, as str() gives it for "
     "an integer.",
     "the number of items of [7, 8, 9] as a string is '3', not '3.0'."),
]


def telling(pair, calls):
    """Two of the calls on which the results of a pair differ (given from short to long): the two shortest ones, unless another
    rival of the task returns the same for both. Then the first two that tell this rival from the others, or from most of them."""
    results = json.loads(pair["key"])
    others = [json.loads(other["key"]) for other in TOGETHER[pair["row"]["task_id"]] if other["key"] != pair["key"]]
    same = lambda chosen: sum(all(answer_key([other[i]]) == answer_key([results[i]]) for i in chosen) for other in others)
    return min(itertools.combinations(calls, min(2, len(calls))), key=same)


def compare_text(pair, order, most=2):
    """Description, function header and both results for some of the calls on which they differ (at most the given number)."""
    row, (a, b) = pair["row"], (pair["old"], pair["new"]) if order == "old first" else (pair["new"], pair["old"])
    views = {i: same_brackets([a[i], b[i]]) for i in a}
    a, b = ({i: view[side] for i, view in views.items()} for side in (0, 1))
    length = {i: len(row["inputs"][i]) + len(short(a[i])) + len(short(b[i])) for i in a}
    calls = sorted(length, key=lambda i: (length[i], i))
    shown = list(telling(pair, calls))
    shown = sorted(shown + [i for i in calls if i not in shown][:most - len(shown)])
    lines = "\n".join(f"{short(shown_calls(row)[i])}\n  Result A: {short(a[i])}\n  Result B: {short(b[i])}" for i in shown)
    return (row["prompt"].rstrip() + "\n\nTwo programs were written for this description. They return different results, "
            "for example:\n\n" + lines)


CHOOSE = """In this collection of descriptions some phrases have a fixed meaning. These are the rules:

{rules}

First say in one short sentence at which point the two results differ (for example: one item more or less, a list instead of a single value, another order, names instead of values, counting from 0 or from 1). Then quote the phrase of the description that decides this point.
Then name the rules that say which of the two results is meant at exactly this point, at most two, the most fitting one first. A rule counts only if the description contains such a phrase and the two results differ in what the rule says.

End with one line in the form
Rules: 4, 12
or, if none of the rules says anything about this point,
Rules: none"""
NOTE = ("(A note on the display, not a part of the description: a tuple and a list with the same items count as equal, and a set "
        "counts as the sorted list of its items.)")
OPEN_POINTS = ("A result is correct if it keeps to everything that the description says, even if it settles in its own way something "
               "that the description leaves open, such as upper or lower case, None or -1, a list or one joined string, one more "
               "level of brackets, or the order of items when no order is given.")
OPEN_WITH_RULES = ("A result is correct if it keeps to everything that the description says, even if it settles in its own way "
                   "something that both the description and the rules above leave open, such as upper or lower case, None or -1, or "
                   "the order of items when no order is given. If a rule above says what a phrase of the description means, a "
                   "result that differs from it is not correct.")
COMPARE = """Compare both results with the description, phrase by phrase. A result is not correct if it breaks something that the description says (what is computed or counted, which items, which order, which format, a special case), or if it is wrong when you work out the call.
{open}
Settle each point once.

End with one line: "Correct: A", "Correct: B", "Correct: both" or "Correct: neither"."""


def rule_order(order):
    """The second order of the results also shows the rules in reversed order."""
    return list(range(len(RULES)))[:: 1 if order == "old first" else -1]


def choose_prompt(pair, order):
    rules = "\n".join(f"{n}. {RULES[i][0].capitalize()}: {RULES[i][1]}" for n, i in enumerate(rule_order(order), 1))
    return [{"role": "user", "content": compare_text(pair, order) + "\n\n" + CHOOSE.format(rules=rules)}]


def chosen_rules(records, key):
    """At most two rules that at least half of the four answers name."""
    named, answers = Counter(), 0
    for order in ORDERS2:
        for text in records[f"{key}|{order}"]["texts"]:
            line = re.findall(r"(?im)^\W*rules\W*:\W*(.*)$", text)
            if line:
                numbers = dict.fromkeys(int(n) for n in re.findall(r"\d+", line[-1]))
                named.update([rule_order(order)[n - 1] for n in numbers if 1 <= n <= len(RULES)][:2])
                answers += 1
    return [i for i, n in named.most_common() if n * 2 >= answers][:2]


FACTS = """About this description: its author had the finished program at hand and put into one sentence what the program returns. So every phrase stands for something that the program really does, also a phrase that looks odd, unnecessary or contradictory. The calls are ordinary calls of this program, none of them is a mistake: if an argument is not of the kind that the sentence speaks of first, look for the phrase that covers this case. The program takes every argument as it is given, even if its value does not fit its meaning. The names of the function and of its parameters are older than the sentence and can be wrong: where a name and the sentence disagree, the sentence counts."""


EXACT_RULES = {  # an exact description spells the answers the way the function returns them, a short one only names them
    "named answers": ("The sentence names the possible answers: the word that applies is returned as text, spelled exactly as in the "
                      "sentence, with the same capital and small letters.",
                      "\"to return the size of a shirt, small below 40 and large from 40 on\" returns 'small' or 'large'.")}


def rule_line(i, exact):
    name, rule, example = RULES[i]
    rule, example = EXACT_RULES.get(name, (rule, example)) if exact else (rule, example)
    return f"- {rule} Example: {example}"


def compare_head(pair, order, rules, most=2):
    """Description, both results, a note if tuples or sets are shown, and the chosen rules."""
    text = compare_text(pair, order, most)
    quoted = r"'(?:[^'\\]|\\.)*'|\"(?:[^\"\\]|\\.)*\""
    views = [value for i in pair["old"] for value in same_brackets([pair["old"][i], pair["new"][i]])]
    if any(re.search(r"[({]", re.sub(quoted, "", value)) for value in views):
        text += "\n\n" + NOTE
    if pair["row"]["task_id"] not in OWN_WORDING:
        text += "\n\n" + FACTS
    if rules:
        text += ("\n\nHow such phrases are meant in this collection of tasks, each with an example from another task:\n"
                 + "\n".join(rule_line(i, pair["row"]["task_id"] not in OWN_WORDING) for i in rules))
    return text


def compare_prompt(pair, order, rules):
    question = COMPARE.format(open=OPEN_WITH_RULES if rules else OPEN_POINTS)
    most = 4 if pair["row"]["task_id"] in OWN_WORDING else 2
    return [{"role": "user", "content": compare_head(pair, order, rules, most) + "\n\n" + question}]


STEPS_ASK = """Some descriptions tell of steps that are made one after another (a swap, a move, a jump, a removal, an addition, ...) and ask whether something can be reached with them, or for the fewest steps, the best sum or the best result that can be reached. Is this such a description?

First say in one short sentence what a single step does, if there is one. Then end with one line: "Answer: yes" or "Answer: no"."""
STEPS = """This description tells of steps that are made one after another, so a result can be checked by writing the steps down:
1. Say in one sentence what a single step does. Keep to the words of the description (what is taken, from where, where it goes), even if you know another version of this problem. Whatever the description leaves free, such as which item or which place, can be chosen anew in every step.
2. For each call, try to reach both results. Write one step per line, with everything as it is after that step, and check each step against your sentence.
3. Steps that work are a proof. A result is not correct if it says that something cannot be done although your steps do it, or if your steps do better than it says. Say that something cannot be done only after you have tried every possible first step."""
VERDICT_LINE = 'End with one line: "Correct: A", "Correct: B", "Correct: both" or "Correct: neither".'


def says_yes(text):
    found = re.findall(r"(?i)answer\W{0,6}(yes|no)\b", text)
    return bool(found) and found[-1].lower() == "yes"


def steps_prompt(pair, order, rules):
    return [{"role": "user", "content": "\n\n".join([compare_head(pair, order, rules), STEPS, OPEN_WITH_RULES if rules else OPEN_POINTS, VERDICT_LINE])}]


def verdict(records, key):
    """Mean over the four answers of P(only the other result is correct) - P(only the answer of step 6 is correct)."""
    values = [(p["b"] - p["a"]) * (1 if order == "old first" else -1)
              for order in ORDERS2 for p in records[f"{key}|{order}"]["p"]]
    return sum(values) / len(values)


ORDERS2 = ("old first", "new first")
TOGETHER = {}  # task id -> its comparisons
for key, pair in PAIRS.items():
    TOGETHER.setdefault(key.split("|")[0], []).append(pair)
CHOICES = run_compare("choose", "answers", {f"{key}|{order}": choose_prompt(pair, order)
                                            for key, pair in PAIRS.items() for order in ORDERS2})
CHOSEN = {key: chosen_rules(CHOICES, key) for key in PAIRS}
SAID = run_compare("choose_steps", "answers", {tid: [{"role": "user", "content": pairs[0]["row"]["prompt"].rstrip() + "\n\n" + STEPS_ASK}]
                                               for tid, pairs in TOGETHER.items() if tid not in OWN_WORDING})
WITH_STEPS = {tid for tid, record in SAID.items() if any(says_yes(text) for text in record["texts"])}
print(f"{len(WITH_STEPS)} of {len(SAID)} precise descriptions tell of steps: {' '.join(sorted(WITH_STEPS))}")
in_steps = lambda key: key.split("|")[0] in WITH_STEPS
WITH_RULES = run_compare("with_rules", "verdicts", {f"{key}|{order}": compare_prompt(pair, order, CHOSEN[key])
                                                    for key, pair in PAIRS.items() if CHOSEN[key] and not in_steps(key) for order in ORDERS2})
WITHOUT = run_compare("without_rules", "verdicts", {f"{key}|{order}": compare_prompt(pair, order, [])
                                                    for key, pair in PAIRS.items() if not CHOSEN[key] and not in_steps(key) for order in ORDERS2})
BY_STEPS = run_compare("by_steps", "long verdicts", {f"{key}|{order}": steps_prompt(pair, order, CHOSEN[key])
                                                     for key, pair in PAIRS.items() if in_steps(key) for order in ORDERS2})
for i, record in BY_STEPS.items():
    (WITH_RULES if CHOSEN[i.rsplit("|", 1)[0]] else WITHOUT)[i] = record

# %% [markdown]
## 14b. Step 9b: programs that try every step

Step 9 found the exact descriptions that tell of steps made one after another. The usual programs for them contain a formula or a rule that the model remembers from a similar problem, and a small difference in the wording makes it wrong. A program that tries every step needs no formula: it only has to say correctly what one step does. So Qwen3.5-9B writes eight more programs for these descriptions, with one helper function for a single step and a search through all states that can be reached (the idea of Thought of Search, Katz et al., 2024). The model writes the whole program; this notebook contains no search of its own.

If at least 7 of the 8 programs return the same result, step 12 takes it, as step 5 does with the reasoning programs. Otherwise they change nothing.

# %%
EVERY_STEP = """Write the complete Python function `{entry}`.

The description tells of steps that are made one after another. Do not use a formula, a shortcut or the known solution of a similar problem: small differences in the wording change the result. Let the program find the result by trying out the steps:
1. One helper function returns every state that a given state can become by ONE step. Keep to the words of the description (what is taken, from where, where it goes). Whatever the description leaves free, such as which item or which place, is chosen anew in every step, so the helper must try all choices.
2. Starting from the given inputs, visit all states after one step, then all states after two steps, and so on, and remember the states you have seen so that the search ends. If a step leaves no choice, the search is a plain simulation.
3. Read the result off the states that you reached. Say that something is impossible only if the search ended without reaching it.

Follow every detail of the description exactly (return value and type, ordering, bounds, edge cases). Give the final code in one ```python block with the imports it needs and no tests or examples."""
STEP_ROWS = [row for row in TEST if row["task_id"] in WITH_STEPS]
TRIED = run_qwen("every_step_think", QWEN35, [
    (row["task_id"], [{"role": "user", "content": with_calls(row) + "\n\n" + EVERY_STEP.format(entry=row["entry_point"])}], 8,
     {"think": 6144, "answer": 1536}) for row in STEP_ROWS], 2560)


def agreed_result(row):
    """The outputs that at least 7 of the 8 programs return, otherwise None."""
    outputs = run_codes(row, [clean_code(text, row) for text in TRIED[row["task_id"]]["texts"]])
    found = shares(outputs)
    best = max(found, key=found.get, default=None)
    if best is None or found[best] < 7 / 8:
        return None
    return next(o for o in outputs if o and not all_none(o) and answer_key(o) == best)


BY_TRYING = {row["task_id"]: result for row in STEP_ROWS if (result := agreed_result(row))}
print(f"The programs that try every step agree for {len(BY_TRYING)} of {len(STEP_ROWS)} descriptions: {' '.join(BY_TRYING)}")

# %% [markdown]
## 15. Step 10: the reverse test for the exact descriptions

An exact description was written to fit the author's program. So the right program should make the given sentence more likely than a wrong one. For every result, Qwen3.5-9B reads six similar solved train and dev tasks (program, description) and then a typical program that gives this result, and the log-probability of the given description as the next text is taken. Nothing is generated. "Typical" means the most frequent programs behind a result, at most three, without comments and docstrings; their probabilities are averaged.

In our tests this did not work with the calls and results alone, and Coder-7B and Qwen3-8B were worse at it than Qwen3.5-9B.

# %%
REVERSE_INTRO = "Programs of one collection, each followed by the sentence that says exactly what its function returns.\n\n"


def bare_code(code):
    """The program without comments and docstrings, in one uniform layout."""
    tree = ast.parse(code)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.ClassDef)) and ast.get_docstring(node, clean=False) is not None:
            node.body = node.body[1:] or [ast.Pass()]
    return ast.unparse(tree)


def typical_programs(codes, most=3):
    forms = Counter()
    for code in codes:
        try:
            forms[bare_code(code)] += 1
        except (SyntaxError, ValueError, RecursionError):
            continue
    return [code for code, _ in forms.most_common() if len(code) < 3000][:most]


def reverse_examples(row, count=6):
    """The most similar solved tasks, the most similar one last."""
    shown = {}
    for example in similar_examples(row, len(EXAMPLES)):
        if len(shown) < count and len(example["code"]) < 900:
            shown.setdefault(example["task_id"], f"Program:\n{fenced(bare_code(example['code']))}\n"
                                                 f"Description: {description(example)}\n\n")
    return REVERSE_INTRO + "".join(list(shown.values())[::-1])


REVERSE_PROMPTS = {}  # {"task|result|number of the program": (text before the description, description)}
for key, pair in PAIRS.items():
    tid = pair["row"]["task_id"]
    if tid in OWN_WORDING:
        continue
    for name, codes in ((f"{tid}|answer", pair["codes"]["old"]), (key, pair["codes"]["new"])):
        if f"{name}|0" not in REVERSE_PROMPTS:
            for number, code in enumerate(typical_programs(codes)):
                REVERSE_PROMPTS[f"{name}|{number}"] = (reverse_examples(pair["row"]) + f"Program:\n{fenced(code)}\nDescription:",
                                                       " " + description(pair["row"]))
LIKELIHOOD = {}
for name, record in run_compare("reverse", "reverse", REVERSE_PROMPTS).items():
    LIKELIHOOD.setdefault(name.rsplit("|", 1)[0], []).append(record["ll"])


def mean_likelihood(name):
    """Logarithm of the mean probability over the typical programs of a result."""
    logs = LIKELIHOOD[name]
    return max(logs) + math.log(sum(math.exp(x - max(logs)) for x in logs) / len(logs))


# The difference is divided by 4, because the words of a sentence are no independent witnesses.
REVERSE = {key: math.tanh((mean_likelihood(key) - mean_likelihood(key.split("|")[0] + "|answer")) / 8) for key in PAIRS
           if key in LIKELIHOOD and key.split("|")[0] + "|answer" in LIKELIHOOD}

# %% [markdown]
## 16. Step 11: a slower look at the close cases

Every kind of evidence is read as the probability p that the other result is the right one, and the log-odds log(p / (1 - p)) are added. p is limited to 0.02-0.98, so a sure witness counts more than an unsure one. Here the sum only has to find the close cases, so all kinds count the same; step 12 weights them. So far there are three kinds:

- the comparison (step 9), read with the chosen rules (without rules if none was chosen);
- the plain completions of Coder-7B (step 8): the difference of the two results' shares, for a short description the mean over its six forms;
- the reverse test (step 10), for the exact descriptions only.

If the other result still has a chance of at least 1 in 10 after this, Qwen3.5-9B compares the two results once more in thinking mode. Now it has to name one of them. Both orders are asked twice. If an answer stops before its last line, because its reasoning and its text both ran into their limits, the model gets its own text back with "Answer:" added, and the probabilities of A and B at this place are its vote.

The short descriptions leave the author's habits open, so every single kind of evidence can be sure and wrong: the comparison may follow a rule that does not fit, and reasoning cannot find a habit. There a rival stays in only if every kind of evidence speaks for it.

# %%
PICK = """One of the two results is what the author of this description wanted. Which one does what the description says?
Look at every phrase on which the two results differ.{rule} If the description leaves such a point open, take what a careful reader of this sentence would expect.

End with one line: "Answer: A" or "Answer: B"."""
FOLLOW = " Where one of the rules above speaks about this point, follow it."


def log_odds(signal):
    """signal from -1 (the answer of step 6) to 1 (the other result)."""
    p = min(0.98, max(0.02, (1 + signal) / 2))
    return math.log(p / (1 - p))


def rule_sets(key):
    """The rules that go into the prompts of a pair: only the chosen ones (none, if none was chosen)."""
    return [CHOSEN[key]]


def signals(key):
    """The kinds of evidence of steps 8 to 10, each from -1 (the answer of step 6) to 1 (the other result)."""
    tid, pair = key.split("|")[0], PAIRS[key]
    judged = [verdict(WITH_RULES if rules else WITHOUT, key) for rules in rule_sets(key)]
    forms = [shares(run_codes(pair["row"], codes)) for codes in [PLAIN_CODES[tid], *RECALLED.get(tid, [])]]
    plain = [found.get(pair["key"], 0) - found.get(answer_key(FINAL[tid][1]), 0) for found in forms]
    found = [sum(judged) / len(judged), sum(plain) / len(plain)]
    return found + ([REVERSE[key]] if key in REVERSE else [])


def evidence(key):
    return sum(log_odds(signal) for signal in SIGNALS[key])


def possible(key):
    """A rival of a short description needs the support of every kind of evidence."""
    return key.split("|")[0] not in OWN_WORDING or min(SIGNALS[key]) > 0


def pick_prompt(pair, order, rules):
    question = compare_head(pair, order, rules) + ("\n\n" + STEPS if pair["row"]["task_id"] in WITH_STEPS else "")
    question += "\n\n" + PICK.format(rule=FOLLOW if rules else "")
    return [{"role": "user", "content": question}]


def ask_again_for_a_choice(name, prompts, records):
    """Every answer as a vote from -1 (A) to 1 (B). If an answer stopped before its last line, the model gets its own text back
    with "Answer:" added, and the vote is P(B) - P(A) at this place."""
    letters = {f"{i}|{n}": re.findall(r"(?i)answer\W{0,6}(?:result\W{0,3})?([AB])\b", text)
               for i, *_ in prompts for n, text in enumerate(records[i]["texts"])}
    cut = {f"{i}|{n}": (messages, records[i]["texts"][n]) for i, messages, *_ in prompts for n in range(len(records[i]["texts"]))
           if not letters[f"{i}|{n}"]}
    ends = run_compare(name, "choices", cut) if cut else {}
    vote = lambda i: (1 if letters[i][-1].upper() == "B" else -1) if letters[i] else ends[i]["p"]["b"] - ends[i]["p"]["a"]
    return {i: [vote(f"{i}|{n}") for n in range(len(records[i]["texts"]))] for i, *_ in prompts}


def picked(votes, key, numbers):
    """Mean of the votes: 1 for the second result of the pair, -1 for the first one."""
    mine = [vote * (1 if order == "old first" else -1) for order in ORDERS2 for number in range(numbers)
            for vote in votes[f"{key}|{order}|{number}"]]
    return sum(mine) / len(mine)


SIGNALS = {key: signals(key) for key in PAIRS}
CLOSE = [key for key in PAIRS if possible(key) and evidence(key) >= math.log(1 / 9)]
print(f"{len(CLOSE)} of {len(PAIRS)} comparisons are close")
ASKED = [(f"{key}|{order}|{number}", pick_prompt(PAIRS[key], order, rules), 2)
         for key in CLOSE for order in ORDERS2 for number, rules in enumerate(rule_sets(key))]
LOOKS = run_qwen("think", QWEN35, ASKED, 1024)
LOOKS = ask_again_for_a_choice("last_line", ASKED, LOOKS)
for key in CLOSE:
    SIGNALS[key].append(picked(LOOKS, key, len(rule_sets(key))))

# %% [markdown]
## 17. Step 12: decision

The slower look of step 11 is the fourth kind of evidence. Three of the four kinds come from Qwen3.5-9B, so their errors are not independent: on the labelled comparisons of version 89 their log-odds are correlated by 0.42 on average within a class (the comparison and the slower look by 0.8), while the comparison and Coder-7B's plain completions are not (-0.2). A plain sum would count the same opinion more than once. So each of the three gets the weight 1 / (1 + 2 x 0.42) = 0.54, and the sum is scaled back to its old total weight. The answer of step 6 is replaced by the rival with the highest sum if the odds are at least 3 : 1. For a short description the rival also needs the support of every kind of evidence, the slower look included. At the end, where the programs of step 9b agree, their result is the answer.

The last check looks at the yes/no answers. Whoever writes the calls for a yes/no function tries both outcomes: all 17 yes/no functions of the train and dev tasks return True for some of their calls and False for others. For these tasks our programs also gave results that say the same yes or no for every call, and all of them were wrong (7 results with the original descriptions, 3 with the rewritten ones). So an answer of this kind is replaced by the most supported other result that contains both values. If there is none, it stays. Like the rule that leaves out results that are None for every call, this only looks at the results and is the same for every task.

# %%
SAME_MODEL = 0.54  # weight of each kind of evidence that comes from Qwen3.5-9B: 1 / (1 + 2 * 0.42), see above


def decision(key):
    """The sum of the log-odds with the weights, scaled to the total weight of the plain sum."""
    compared, plain, *others = SIGNALS[key]
    kinds = 3 if key.split("|")[0] in OWN_WORDING else 4
    total = log_odds(plain) + SAME_MODEL * sum(log_odds(signal) for signal in [compared, *others])
    return total * kinds / (1 + SAME_MODEL * (kinds - 1))


def yes_no(outputs):
    return bool(outputs) and all(isinstance(value, bool) for value in outputs)


def both_outcomes(row, outputs):
    """A yes/no answer that is the same for every call gives way to the most supported result that contains both values, if
    there is one."""
    if not yes_no(outputs) or len(outputs) < 2 or len(set(outputs)) == 2:
        return outputs
    others = [FINAL[row["task_id"]][1]] + [found for _, found in rivals(row)[0]]
    return next((found for found in others if yes_no(found) and len(set(found)) == 2), outputs)


EVIDENCE = {key: decision(key) for key in PAIRS if possible(key)}
ANSWERS, changed = {row["task_id"]: FINAL[row["task_id"]][1] for row in TEST}, []
for tid in dict.fromkeys(key.split("|")[0] for key in EVIDENCE):
    best = max((key for key in EVIDENCE if key.split("|")[0] == tid), key=EVIDENCE.get)
    if EVIDENCE[best] >= math.log(3):
        ANSWERS[tid] = PAIRS[best]["outputs"]
        changed.append(tid)
for tid, outputs in BY_TRYING.items():  # step 9b
    if answer_key(outputs) != answer_key(ANSWERS[tid]):
        print(f"{tid}: the answer comes from the programs of step 9b")
        ANSWERS[tid] = outputs
        changed += [tid] * (tid not in changed)
for row in TEST:  # a yes/no function is tested with both outcomes
    tid, outputs = row["task_id"], both_outcomes(row, ANSWERS[row["task_id"]])
    if outputs is not ANSWERS[tid]:
        print(f"{tid}: the same yes or no for every call, replaced by the best supported result that contains both")
        ANSWERS[tid] = outputs
        changed += [tid] * (tid not in changed)
print(f"Step 12 replaced {len(changed)} answers: {' '.join(changed)}")
write_submission(SUBMISSION_PATH, ANSWERS)

# %% [markdown]
## 18. Step 13: a second file for the second final submission

# %%
SECOND = dict(ANSWERS)  # task id -> outputs of the second file: step 12's answers, except where a looser rule below applies


def weighted_sum(found, kinds):
    """The same sum as in decision(), for a list of signals: comparison, plain programs, others."""
    compared, plain, *others = found
    total = log_odds(plain) + SAME_MODEL * sum(log_odds(signal) for signal in [compared, *others])
    return total * kinds / (1 + SAME_MODEL * (kinds - 1))


# Part 1: short descriptions that step 12 left as they were. The slower look is asked with twelve other tasks of the
# collection as examples, each with a short and an exact sentence. Two of the three models write the missing sentences.
MAKE_EXACT = """Below is a Python programming task: its description, the reference solution, and the tests the reference passes.

Description: {description}

Reference solution:
```python
{code}
```

Tests:
{tests}

Rewrite the description in the style of these example descriptions:
{style}

Rules:
- One sentence that starts with "{start}". Keep it short (usually 8 to 25 words) and keep the original wording where you can.
- If the original wording leaves the reference's exact behaviour on these tests unclear or misleading (the return type or format, tuple vs list, the exact strings returned, zero- or one-based positions, inclusive or exclusive bounds, tie-breaking, ordering, what happens in an edge case), state that behaviour briefly, as some examples do. If the original wording is already clear, change little or nothing.
- Describe what the function returns, not how the reference computes it. Do not mention the test values.

Answer with the rewritten description only, on one line."""
MAKE_SHORT = """In a collection of small Python exercises every task was first written as one short sentence. Later some sentences were rewritten so that they say exactly what the author's function returns.
You get an exact sentence and the header of the function. Give back the short sentence as it was first written: everyday words, only what the task is about. Leave out the details that only the exact sentence adds, such as the order of the items, special cases, rounding, or the form of the result, unless the short sentences below also name such things.
Answer with the short sentence alone."""
PRECEDENTS = """The sentence comes from a collection of small Python exercises. Each sentence is a short summary of a finished function, so it can leave open what this function really does. For some other tasks of the collection there is also an exact description of what the author's function returns. The most similar ones, first the short sentence, then the exact description:

{lines}

One of the two results above is what the author's own function returns for the new task. Both results are real, so do not work out the values again. Find out which one it is:
1. Say in one line at which point the two results differ.
2. How did the authors settle this kind of point in the examples above{rules}? Name the examples that really speak about it; most of them will not.
3. Which result fits the sentence and these habits better? If no example speaks about the point, take the usual reading of the sentence.

End with one line: "Answer: A" or "Answer: B"."""
OPENING = r"(?i)write a (?:python )?function to"
STOP_WORDS = set("write a an the python function to of in and or is are if from by with for its it that which whether find return "
                 "check given using use as on at be each all".split())


def sentence(row):
    return row["prompt"].split("\n\nImplement")[0].strip()


def one_line(text):
    return " ".join(re.sub(r"https?://\S+", "", text).split())


def function_line(row):
    return row["prompt"].split("Implement this Python function:")[-1].strip()


def opening(row):
    found = re.match(OPENING, sentence(row))
    return found.group() if found else sentence(row).split(" ", 4)[0]


def alike(first, second):
    return len(first & second) / max(1, len(first | second))


def content_words(text):
    return {word for word in re.findall(r"[a-z0-9']+", text.lower()) if word not in STOP_WORDS}


# 1a. Qwen3-8B sees every solved task with its program and tests and writes the exact sentence. Twelve test descriptions
# (every fiftieth one, without any answer) show the style.
STYLE = "\n".join(f"- {sentence(row)}" for row in list(by_id.values())[::50])
EXACT_TEXTS = run_qwen("exact_think", QWEN3, [
    (row["task_id"], [{"role": "user", "content": MAKE_EXACT.format(
        description=sentence(row), code=row["code"].rstrip(), tests="\n".join(row["test_list"]), style=STYLE, start=opening(row))}], 1)
    for row in EXAMPLES], 1024)
BOTH = []  # (task id, exact sentence, short sentence, header) of the solved tasks whose own program runs in the sandbox
for row in EXAMPLES:
    text = (EXACT_TEXTS[row["task_id"]]["texts"][0].strip().strip("`").strip().splitlines() or [""])[-1].strip().strip('"')
    if not text.lower().startswith(opening(row).lower()) or len(text.split()) > 45:
        text = sentence(row)
    exact, brief = one_line("Write a function to " + re.sub(OPENING + r"\s*", "", text)), one_line(sentence(row))
    outputs = run_codes(row, ["\n".join(row["test_imports"]) + "\n" + row["code"]])[0] if row["inputs"] else None
    if outputs and not all_none(outputs) and len(brief) < 260 and exact != brief:
        BOTH.append((row["task_id"], exact, brief, function_line(row)))

# 1b. With the eight most similar of these pairs as examples, Qwen3.5-9B turns every exact test description back into the
# short sentence that it may have been. These sentences are only used as examples for other tasks. The task itself is
# always asked with its original description.
SHORTEN = {}
for row in EXACT_ROWS:
    nearest = sorted(BOTH, key=lambda pair: (-alike(words(one_line(sentence(row))), words(pair[1])), pair[0]))[:8]
    SHORTEN[row["task_id"]] = [{"role": "system", "content": MAKE_SHORT}] + [
        message for _, exact, brief, line in nearest[::-1]
        for message in ({"role": "user", "content": f"Exact sentence: {exact}\nFunction: {line}"}, {"role": "assistant", "content": brief})
    ] + [{"role": "user", "content": f"Exact sentence: {one_line(sentence(row))}\nFunction: {function_line(row)}"}]
SHORT_TEXTS = run_compare("shorten", "answers", SHORTEN)
SHORT_FORMS = {}  # task id -> short sentence, if it leaves out enough of the exact one
for row in EXACT_ROWS:
    texts = [" ".join(text.strip().strip('"').split()) for text in SHORT_TEXTS[row["task_id"]]["texts"]]
    fitting = [text for text in texts if re.match(r"(?i)write a (python )?function", text) and len(text) < 300]
    exact = content_words(one_line(sentence(row)))
    if fitting and len(exact & content_words(fitting[0])) / max(1, len(exact)) < 0.85:
        SHORT_FORMS[row["task_id"]] = fitting[0]
EXACT_FORMS = {row["task_id"]: row for row in EXACT_ROWS if row["task_id"] in SHORT_FORMS}
print(f"{len(BOTH)} solved tasks in both wordings; a short form for {len(SHORT_FORMS)} of {len(EXACT_ROWS)} exact descriptions")


def sentence_words(row, text):
    return words(text + " def " + row["prompt"].split("def ")[-1].split("\n")[0])


FORM_WORDS = {tid: sentence_words(row, SHORT_FORMS[tid]) for tid, row in EXACT_FORMS.items()}


def precedents(row, count=12):
    """The most similar other tasks that exist in both wordings, the most similar one last."""
    target = sentence_words(row, description(row))
    others = [tid for tid in FORM_WORDS if tid != row["task_id"]]
    return sorted(others, key=lambda tid: (-alike(target, FORM_WORDS[tid]), int(tid[5:])))[:count][::-1]


def precedent_prompt(pair, order, rules):
    lines = "\n".join(f"- {SHORT_FORMS[tid]} -> {description(EXACT_FORMS[tid])}" for tid in precedents(pair["row"]))
    text = PRECEDENTS.replace("{lines}", lines).replace("{rules}", " and in the rules" if rules else "")
    return [{"role": "user", "content": compare_head(pair, order, rules) + "\n\n" + text}]


# 1c. The decision needs the support of the plain programs and of this slower look, but not of the quick comparison. The
# odds have to be at least 6 : 1 instead of 3 : 1.
OPEN_KEYS = [key for key in PAIRS if key.split("|")[0] in OWN_WORDING and key.split("|")[0] not in changed
             and SIGNALS[key][1] > 0 and sum(log_odds(signal) for signal in SIGNALS[key][:2]) >= math.log(1 / 9)]
ASKED_SHORT = [(f"{key}|{order}|0", precedent_prompt(PAIRS[key], order, CHOSEN[key]), 1) for key in OPEN_KEYS for order in ORDERS2]
LOOKS_SHORT = run_qwen("precedent_q35_think", QWEN35, ASKED_SHORT, 1024)
LOOKS_SHORT = ask_again_for_a_choice("precedent_last_line", ASKED_SHORT, LOOKS_SHORT)
for tid in dict.fromkeys(key.split("|")[0] for key in OPEN_KEYS):
    looks = {key: picked(LOOKS_SHORT, key, 1) for key in OPEN_KEYS if key.split("|")[0] == tid}
    sums = {key: weighted_sum([*SIGNALS[key][:2], look], 3) for key, look in looks.items() if look > 0}
    best = max(sums, key=sums.get, default=None)
    if best and sums[best] >= math.log(6):
        SECOND[tid] = PAIRS[best]["outputs"]
part1 = [tid for tid in SECOND if answer_key(SECOND[tid]) != answer_key(ANSWERS[tid])]
print(f"Part 1: {len(OPEN_KEYS)} comparisons of {len({key.split('|')[0] for key in OPEN_KEYS})} short descriptions; "
      f"changed: {' '.join(part1) or 'none'}")

# Part 2: exact descriptions for which the model chose the rule "named order". This rule gets its own text for them, as
# "named answers" did in step 9. Only these comparisons and their slower looks are asked again. The rest is as in step 12.
EXACT_RULES["named order"] = (
    "An exact description names the order of the items whenever a list or a tuple of them comes back (in order, sorted "
    "by, preserving ...): it is followed exactly. If it asks for distinct items and names no order, the function "
    "returns a set, and the items of a set are shown sorted by their text.",
    "\"to return the distinct remainders\" returns a set; the remainders 9, 10 and 2 are shown as [10, 2, 9], because "
    "the text '10' comes before '2', and '2' before '9'.")
ORDER_RULE = next(i for i, (name, *_) in enumerate(RULES) if name == "named order")
AGAIN = [key for key in PAIRS if key.split("|")[0] not in OWN_WORDING and ORDER_RULE in CHOSEN[key]]
ORDER_VERDICTS = {}
for name, kind, ask, keys in (
        ("order_rules", "verdicts", compare_prompt, [key for key in AGAIN if not in_steps(key)]),
        ("order_steps", "long verdicts", steps_prompt, [key for key in AGAIN if in_steps(key)])):
    if keys:
        ORDER_VERDICTS.update(run_compare(name, kind, {
            f"{key}|{order}": ask(PAIRS[key], order, CHOSEN[key]) for key in keys for order in ORDERS2}))
AGAIN_SIGNALS = {key: [verdict(ORDER_VERDICTS, key), *signals(key)[1:]] for key in AGAIN}
CLOSE_AGAIN = [key for key in AGAIN if sum(log_odds(signal) for signal in AGAIN_SIGNALS[key]) >= math.log(1 / 9)]
ASKED_AGAIN = [(f"{key}|{order}|0", pick_prompt(PAIRS[key], order, CHOSEN[key]), 2) for key in CLOSE_AGAIN for order in ORDERS2]
LOOKS_AGAIN = run_qwen("order_think", QWEN35, ASKED_AGAIN, 1024)
LOOKS_AGAIN = ask_again_for_a_choice("order_last_line", ASKED_AGAIN, LOOKS_AGAIN)
for key in CLOSE_AGAIN:
    AGAIN_SIGNALS[key].append(picked(LOOKS_AGAIN, key, 1))
TASK_ROWS = {row["task_id"]: row for row in TEST}
for tid in dict.fromkeys(key.split("|")[0] for key in AGAIN):
    sums = {key: weighted_sum(AGAIN_SIGNALS[key], 4) if key in AGAIN_SIGNALS else EVIDENCE[key]
            for key in PAIRS if key.split("|")[0] == tid}
    best = max(sums, key=sums.get)
    outputs = PAIRS[best]["outputs"] if sums[best] >= math.log(3) else FINAL[tid][1]
    SECOND[tid] = both_outcomes(TASK_ROWS[tid], BY_TRYING.get(tid, outputs))
part2 = [tid for tid in SECOND if tid not in part1 and answer_key(SECOND[tid]) != answer_key(ANSWERS[tid])]
print(f"Part 2: {len(AGAIN)} comparisons of {len({key.split('|')[0] for key in AGAIN})} exact descriptions; "
      f"changed: {' '.join(part2) or 'none'}")
write_submission(OUTPUT_DIR / "submission_second.csv", SECOND)
print(f"Total time of this run: {(time.time() - NOTEBOOK_START) / 60:.1f} min")
