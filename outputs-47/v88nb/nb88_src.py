# %% [markdown]
# Code Generation (version 88: Coder-7B + Qwen3-8B + Qwen3.5-9B)

Three models write candidate programs, every candidate is executed in a sandbox, and the outputs vote.

| Step | Model | What it does | Per task |
|---|---|---|---|
| 1 | Qwen2.5-Coder-7B-Instruct | 3 retrieved examples (in-context learning) + the task's call arguments | 2 × 20 programs |
| 2 | Qwen3-8B, thinking mode | reasons, then writes a program | 4 programs |
| 3 | Qwen3-8B | self-repair: sees what its own program returned and may fix it; uncertain tasks get a second round | 4 programs |
| 4 | Qwen3.5-9B, thinking mode | reasons, then writes a program; votes only where the answer is made of numbers or true/false values | 4 programs |
| 5 | – | execution voting; if at least 7 of the 8 reasoning programs agree, their answer is taken | 1 winner |
| 6 | Qwen3-8B | four independent checks of the winner; replaced only if at least 3 agree on the same new outputs | answer of version 87 |
| 7 | Coder-7B, then all three | only for tasks whose programs disagree: Coder-7B continues a Python file after similar solved tasks; all three models name the right option after reading the solved cases of the train and dev tasks | 40 programs, 3 × 8 option probabilities |
| 8 | – | vote with weights learned from the train and dev tasks | final answer |

Every task gets the same prompts. The test descriptions are used exactly as they are, and no prompt, rule or algorithm is written for a single task or type of task. All three models are used for inference only; no gradients are computed. The fine-tuning experiments are described in the report (question 2).

Public leaderboard: **@@SCORE_EN@@**. The notebook writes two files: `submission_v87.csv` (after step 6) and `submission.csv` (after step 8, version 88). Versions 45 to 86 contained rules or rewritten descriptions for single test tasks (public score up to 0.9700). This version contains none of them. The report is at the end of this notebook.

**Hardware:** developed and run on two RTX 3090 GPUs (24 GB, bf16). Qwen3-8B and Qwen3.5-9B run in vLLM with FP8 weights, Coder-7B in transformers with bf16 weights. The notebook has not been tested on Kaggle's T4 GPUs, which have no bf16.

**How the saved outputs were produced:** the full generation takes about 8 hours on two GPUs, so the outputs shown here come from running this notebook with `HW4_REUSE_DIR` set to the saved model answers. Everything else (prompts, sandbox execution, voting, dev scores and the CSV) is computed in this notebook, and the CSV is the submitted file. The saved answers were collected over several versions. Whenever a prompt changed, it was answered again, so every answer belongs to the prompt that this notebook builds. Without `HW4_REUSE_DIR`, all steps run from scratch, and sampling differences can change a few answers.

# %%
# Generative AI usage: this notebook (pipeline code, prompts and report) was written with help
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

Only the competition files are used. Each test input is a Python tuple of positional arguments. The train and dev tasks have assertions instead, so their call arguments are read from the assertions. Their right results are used to score dev, and in steps 7 and 8 as solved examples and to learn the vote weights.

# %%
import ast
import builtins
import csv
import gc
import json
import math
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
                    "qwen35_out.jsonl", "check_out.jsonl", "coder_train_out.jsonl", "qwen3_train_out.jsonl",
                    "qwen35_train_out.jsonl", "plain_out.jsonl", "picks_qwen35_out.jsonl", "picks_qwen3_out.jsonl",
                    "picks_coder_out.jsonl"]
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
| No external training data | Nothing is trained. The in-context examples, the solved picks and the vote weights come from `train.jsonl` and `dev.jsonl`. |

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
## 10. Step 7: more evidence for the tasks whose programs disagree

Steps 1 to 6 are version 87. On about 40% of the tasks its programs return different results, and the fixed vote weights decide. Version 88 asks the same three models for two more kinds of evidence and learns from the train and dev tasks how much each kind is worth.

1. **Plain completions.** Coder-7B continues an ordinary Python file: eight similar solved tasks (task, function, calls, the author's own code), then the header of the new task. No chat, no instructions. Such a continuation shows the habits of the people who wrote this data set, while the reasoning models follow the literal text. 40 samples per task.
2. **Solved picks.** On the train and dev tasks the programs disagree as well, and there the right result is known. Every model reads all these solved cases (description, results of the different programs, the right option), the four most similar ones again, and then one more item. We read the probability of every option letter, averaged over eight orders of the options. No reasoning text is generated.

Both use the same text for every task. The next cell lets the three models answer the train tasks with the prompts of steps 1, 2 and 4.

# %%
CODER_REVISION = "c03e6d358207e414f1eca0bb1891e29f1db0e242"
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


CODER_VLLM = (CODER, CODER_REVISION)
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
DISPUTED = [row for row in TEST if row["task_id"] in OPTIONS]
print(f"Disputed: {len(DISPUTED)} of {len(TEST)} test tasks; solved picks from train and dev: {len(SOLVED)}")

# %% [markdown]
**The two prompts.** The choice prompt shows the three calls on which the options differ most.

# %%
def description(row):
    text = " ".join(row["prompt"].split("\n\nImplement")[0].split())
    return re.sub(r"\s*https?://\S+|\s*geeksforgeeks\S+", "", text)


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
## 11. Step 8: vote with learned weights

Every option of a disputed task gets a score: the weighted sum of the square roots of its shares in the four kinds of chat programs and in the plain completions, plus a weighted letter term. The option with the highest score is the answer. All other tasks keep the answer of version 87.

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
write_submission(SUBMISSION_PATH, ANSWERS)
print(f"Total time of this run: {(time.time() - NOTEBOOK_START) / 60:.1f} min")
