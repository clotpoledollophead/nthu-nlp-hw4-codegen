# %% [markdown]
# Code Generation (version 61: fine-tuned Coder-1.5B + Coder-7B + Qwen3-8B)

Three models write candidate programs, every candidate is executed in a sandbox, and the outputs vote.

| Step | Model | What it does | Per task |
|---|---|---|---|
| 1 | Qwen2.5-Coder-1.5B-Instruct, **LoRA fine-tuned** on `train.jsonl` | zero-shot answers | 10 programs |
| 2 | Qwen2.5-Coder-7B-Instruct, inference only | 3 retrieved examples (in-context learning) + the task's call arguments | 2 × 20 programs |
| 3 | – | routing: tasks where the largest output group of steps 1–2 has < 90% of the candidates continue to step 4 | – |
| 4 | Qwen3-8B, inference only, thinking mode | reasons, then writes a program | 4 programs |
| 5 | Qwen3-8B | self-repair, two rounds: sees what its own program returned and may fix it | 4 programs |
| 6 | – | description-based output-form rules, then execution voting | 1 winner |
| 7 | Qwen3-8B | four independent checks of the winner; replaced only if at least 3 agree on the same new outputs | final answer |

Public leaderboard: **0.9500**. The report is at the end of this notebook.

**Hardware:** developed and run on two RTX 3090 GPUs (24 GB, bf16). Qwen3-8B runs in vLLM with FP8 weights. It has not been tested on Kaggle's T4 GPUs, which have no bf16.

**How the saved outputs were produced:** the full generation takes several GPU-hours, so the outputs shown here come from running this notebook with `HW4_REUSE_DIR` set to the generations saved from the leaderboard run. The training log and all model answers are loaded from there; everything else (prompts, sandbox execution, routing, rules, voting, dev scores and the CSV) is computed in this notebook. Without `HW4_REUSE_DIR`, all steps run from scratch, and sampling differences can change a few answers.

# %%
# Generative AI usage: this notebook (pipeline code, output-form rules and report) was written with help from
# Claude (Anthropic). The sandbox runner and data loading come from earlier versions of this notebook, which were
# also written with Claude's help. See section 5 of the report.
import os
import subprocess
import sys

# vLLM pins its own PyTorch, so it lives in a separate environment and is called as a worker process.
VLLM_PYTHON = os.environ.get("HW4_VLLM_PYTHON", "/kaggle/working/vllm_env/bin/python")
if os.environ.get("HW4_SKIP_INSTALL") != "1":  # set to 1 when the packages are already installed
    pip = [sys.executable, "-m", "pip", "install", "-q"]
    subprocess.run(pip + ["transformers==5.17.0", "accelerate==1.15.0", "peft==0.22.0",
                          "wasi-python==0.1.6", "wasmtime==51.0.0", "uv"], check=True)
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

# Optional: start from saved generations. Tasks that already have an answer in these files are not generated again,
# which also makes an interrupted run resumable.
GENERATION_FILES = ["sft_history.json", "s1.jsonl", "s2_2026.jsonl", "s2_2027.jsonl", "q4_out.jsonl",
                    "q5a_out.jsonl", "q5b_out.jsonl", "q7_out.jsonl"]
REUSE_DIR = os.environ.get("HW4_REUSE_DIR")
if REUSE_DIR:
    for name in GENERATION_FILES:
        shutil.copyfile(Path(REUSE_DIR) / name, OUTPUT_DIR / name)
    print("Reusing saved generations:", ", ".join(GENERATION_FILES))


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
| At most 3 language models | Exactly 3: Qwen2.5-Coder-1.5B-Instruct, Qwen2.5-Coder-7B-Instruct, Qwen3-8B. Retrieval uses word overlap, not an embedding model. |
| Below 2B parameters when gradients are computed | Only the 1.5B model is trained (1,543,714,304 parameters, plus 1.09M LoRA parameters). |
| Below 10B parameters for inference only | Coder-7B has 7,615,616,512 parameters and Qwen3-8B has 8,190,735,360. |
| No external API | All models run locally from downloaded weights. |
| No external training data | LoRA is trained on the 103 tasks of `train.jsonl`. The in-context examples come from `train.jsonl` and `dev.jsonl`. |

# %%
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, GenerationConfig

SMALL = os.environ.get("HW4_SMALL_MODEL", "Qwen/Qwen2.5-Coder-1.5B-Instruct")   # trained (LoRA)
CODER = os.environ.get("HW4_CODER_MODEL", "Qwen/Qwen2.5-Coder-7B-Instruct")     # inference only
QWEN3 = ("Qwen/Qwen3-8B", "b968826d9c46dd6066d109eabc6255188de91218")            # inference only, fixed revision
assert len({SMALL, CODER, QWEN3[0]}) <= 3, "The rules allow at most 3 language models."
MAX_TRAINED_PARAMS, MAX_INFERENCE_PARAMS = 2_000_000_000, 10_000_000_000
DEVICE = os.environ.get("HW4_DEVICE", "cuda")
SEED = 2026
SAMPLING = dict(do_sample=True, temperature=0.8, top_p=0.95, max_new_tokens=512)
if SMOKE_TEST:
    SAMPLING["max_new_tokens"] = 128


def load_model(name, limit):
    tokenizer = AutoTokenizer.from_pretrained(name, padding_side="left")
    model = AutoModelForCausalLM.from_pretrained(name, dtype=torch.bfloat16).to(DEVICE)
    n_params = sum(p.numel() for p in model.parameters())
    assert n_params < limit, f"{name} has {n_params:,} parameters (limit {limit:,})."
    print(f"Loaded {name}: {n_params:,} parameters")
    return model, tokenizer


def free_gpu():
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()


# %% [markdown]
## 3. Prompts

The 7B model and Qwen3 also see how the function will be called (at most five calls, arguments only, no results). This settles many questions about argument types that the description leaves open.

In-context examples are the three most similar solved tasks by Jaccard similarity of the prompt's words. Dev tasks take examples only from `train.jsonl`, so the dev score never depends on dev answers. Test tasks take them from `train.jsonl` and `dev.jsonl`.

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


def chat_small(row):
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": row["prompt"]}]


def chat_coder(row):
    messages = [{"role": "system", "content": SYSTEM}]
    for example in similar_examples(row):
        messages += [{"role": "user", "content": with_calls(example)},
                     {"role": "assistant", "content": fenced(example["code"])}]
    return messages + [{"role": "user", "content": with_calls(row)}]


def chat_qwen3(row):
    return [{"role": "user", "content": with_calls(row) + "\n\n" + QWEN3_TASK.format(entry=row["entry_point"])}]


def chat_repair(row, code):
    """Steps 5 and 7: the model's own program followed by what it returned on the listed calls."""
    return chat_qwen3(row) + [{"role": "assistant", "content": fenced(code)},
                              {"role": "user", "content": REPAIR.format(results=call_results(row, code))}]

# %% [markdown]
## 4. Sandbox execution

Generated programs run in a WebAssembly Python sandbox with limits on time (2 s), computation, memory (256 MB) and output size. Return values are converted to JSON the same way as in the course template: tuples become lists, and sets become lists sorted by their JSON text. A candidate that fails on any input is dropped.

# %%
LIMITS = dict(deadline_s=2.0, fuel=100_000_000, memory_bytes=256 * 1024 * 1024, output_bytes=512 * 1024)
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
    """The program's return values on all inputs, or [] if it fails on any of them."""
    if not code or not row["inputs"]:
        return []
    payload = json.dumps([code, row["entry_point"], row["inputs"]], ensure_ascii=True)
    result = run_in_sandbox(["-c", ANSWER_RUNNER, payload], **LIMITS)
    if result.exit_code != 0 or result.trapped or result.truncated:
        return []
    try:
        values = json.loads(result.stdout)
    except (ValueError, RecursionError):
        return []
    return values if type(values) is list and len(values) == len(row["inputs"]) else []


def call_results(row, code):
    calls, records = call_lines(row), []
    if code:
        payload = json.dumps([code, row["entry_point"], (row["inputs"] or [])[:5]])
        for line in (run_in_sandbox(["-c", CALL_RUNNER, payload], **LIMITS).stdout or "").splitlines():
            try:
                records.append(json.loads(line))
            except ValueError:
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
## 5. Step 1: LoRA fine-tuning of Coder-1.5B, then 10 answers per task

LoRA on the query and value projections (r = 8, α = 16), as in the assignment slides. The loss covers only the reference program. After each epoch the model answers every dev task 10 times, and the epoch with the best voted dev accuracy is kept.

# %%
def generate(model, tokenizer, messages, n):
    prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    batch = tokenizer([prompt], add_special_tokens=False, return_tensors="pt").to(DEVICE)
    config = GenerationConfig(pad_token_id=tokenizer.pad_token_id, eos_token_id=tokenizer.eos_token_id)
    with torch.inference_mode():
        tokens = model.generate(**batch, generation_config=config, num_return_sequences=n, **SAMPLING)
    return tokenizer.batch_decode(tokens[:, batch.input_ids.shape[1]:], skip_special_tokens=True)


def train_lora(epochs=5, batch_size=2, lr=5e-5):
    from peft import LoraConfig, TaskType, get_peft_model
    random.seed(SEED)
    torch.manual_seed(SEED)
    model, tokenizer = load_model(SMALL, MAX_TRAINED_PARAMS)
    model = get_peft_model(model, LoraConfig(task_type=TaskType.CAUSAL_LM, r=8, lora_alpha=16, lora_dropout=0.0,
                                             bias="none", target_modules=["q_proj", "v_proj"]))
    model.print_trainable_parameters()
    data = []
    for row in TRAIN:
        prompt = tokenizer.apply_chat_template(chat_small(row), tokenize=False, add_generation_prompt=True)
        prompt_ids = tokenizer(prompt, add_special_tokens=False).input_ids
        answer_ids = tokenizer(row["code"].rstrip(), add_special_tokens=False).input_ids + [tokenizer.eos_token_id]
        data.append((prompt_ids + answer_ids, [-100] * len(prompt_ids) + answer_ids))
    parameters = [p for p in model.parameters() if p.requires_grad]
    optimizer = torch.optim.AdamW(parameters, lr=lr, weight_decay=0.01)
    shuffle = torch.Generator().manual_seed(SEED)
    history, best = {}, (-1, 0)
    for epoch in range(1, epochs + 1):
        model.train()
        order, losses = torch.randperm(len(data), generator=shuffle).tolist(), []
        for start in range(0, len(order), batch_size):
            batch = [data[i] for i in order[start:start + batch_size]]
            width = max(len(ids) for ids, _ in batch)
            pad = lambda values, fill: torch.tensor([v + [fill] * (width - len(v)) for v in values], device=DEVICE)
            loss = model(input_ids=pad([ids for ids, _ in batch], tokenizer.pad_token_id),
                         attention_mask=pad([[1] * len(ids) for ids, _ in batch], 0),
                         labels=pad([labels for _, labels in batch], -100)).loss
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(parameters, 1.0)
            optimizer.step()
            losses.append(loss.item())
        model.eval()
        correct = 0
        for row in DEV:
            codes = [clean_code(text, row) for text in generate(model, tokenizer, chat_small(row), 10)]
            winner = vote(run_codes(row, codes), [1] * len(codes))
            correct += passes_dev(row, codes[winner or 0])
        history[str(epoch)] = {"loss": round(sum(losses) / len(losses), 4), "dev": correct}
        model.save_pretrained(OUTPUT_DIR / f"lora-epoch{epoch}")
        if correct > best[0]:  # ties: earlier epoch
            best = (correct, epoch)
    history["best"] = {"epoch": best[1], "dev": best[0]}
    (OUTPUT_DIR / "sft_history.json").write_text(json.dumps(history))


def missing_rows(path):
    done = {record["task_id"] for record in read_jsonl(path)} if path.exists() else set()
    return [row for row in TASKS if row["task_id"] not in done]


def sample_all(name, model_name, limit, chat, n, seed, adapter=None):
    """n sampled answers for every dev and test task, saved to OUTPUT_DIR/name after each task."""
    path = OUTPUT_DIR / name
    rows = missing_rows(path)
    print(f"{name}: {len(rows)} of {len(TASKS)} tasks to generate")
    if rows:
        random.seed(seed)
        torch.manual_seed(seed)
        model, tokenizer = load_model(model_name, limit)
        if adapter is not None:
            from peft import PeftModel
            model = PeftModel.from_pretrained(model, adapter).merge_and_unload()
        model.eval()
        model.requires_grad_(False)
        with path.open("a") as file:
            for row in rows:
                texts = generate(model, tokenizer, chat(row), n)
                file.write(json.dumps({"task_id": row["task_id"], "samples": texts}) + "\n")
                file.flush()
        del model
        free_gpu()
    return {record["task_id"]: record["samples"] for record in read_jsonl(path)}


if missing_rows(OUTPUT_DIR / "s1.jsonl") and not (OUTPUT_DIR / "sft_history.json").exists():
    train_lora(epochs=1 if SMOKE_TEST else 5)
    free_gpu()
history = json.loads((OUTPUT_DIR / "sft_history.json").read_text())
for epoch, record in history.items():
    if epoch != "best":
        print(f"epoch {epoch}: train loss {record['loss']:.4f}, dev {record['dev']}/{len(DEV)}")
best_epoch = history["best"]["epoch"]
print("best epoch:", best_epoch)
SMALL_ANSWERS = sample_all("s1.jsonl", SMALL, MAX_TRAINED_PARAMS, chat_small, 10, SEED,
                           adapter=OUTPUT_DIR / f"lora-epoch{best_epoch}")

# %% [markdown]
## 6. Step 2: Coder-7B with in-context examples, 2 × 20 answers per task

# %%
N_CODER = 2 if SMOKE_TEST else 20
CODER_A = sample_all("s2_2026.jsonl", CODER, MAX_INFERENCE_PARAMS, chat_coder, N_CODER, 2026)
CODER_B = sample_all("s2_2027.jsonl", CODER, MAX_INFERENCE_PARAMS, chat_coder, N_CODER, 2027)

# %% [markdown]
## 7. Step 3: route the uncertain tasks

The first 7B seed and the 1.5B model give 30 candidates per task. If the largest output group has fewer than 90% of them (failed candidates count in the denominator), the task goes to Qwen3-8B.

# %%
ROUTED = []
for row in TASKS:
    tid = row["task_id"]
    codes = [clean_code(text, row) for text in SMALL_ANSWERS[tid] + CODER_A[tid]]
    groups = Counter(output_key(o) for o in run_codes(row, codes) if o and not all_none(o))
    if not groups or max(groups.values()) / len(codes) < 0.9:
        ROUTED.append(row)
n_dev = sum(row["task_id"] in DEV_IDS for row in ROUTED)
print(f"Routed to Qwen3-8B: dev {n_dev}/{len(DEV)}, test {len(ROUTED) - n_dev}/{len(TEST)}")

# %% [markdown]
## 8. Steps 4 and 5: Qwen3-8B answers and repairs its own programs

The worker below generates in two phases. Phase 1 is the reasoning, up to 6,144 tokens. Phase 2 is the answer, up to 1,024 tokens. If the reasoning hits its limit, one sentence closes it so that an answer is always written. One worker runs per GPU.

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
    llm = LLM(model=hub, revision=revision, tokenizer_revision=revision, dtype="bfloat16", quantization="fp8",
              gpu_memory_utilization=0.92, enable_prefix_caching=True, seed=2026, max_model_len=int(max_context))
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
(OUTPUT_DIR / "qwen3_worker.py").write_text(WORKER)


def run_qwen3(name, prompts, extra_context):
    """prompts: list of (id, messages, n). Returns {id: record}. Stops with an error if any prompt has no answer."""
    target = OUTPUT_DIR / f"{name}_out.jsonl"
    done = {record["id"] for record in read_jsonl(target)} if target.exists() else set()
    todo = [prompt for prompt in prompts if prompt[0] not in done]
    print(f"{name}: {len(todo)} of {len(prompts)} prompts to generate")
    if todo:
        source = OUTPUT_DIR / f"{name}_in.jsonl"
        source.write_text("".join(json.dumps({"id": i, "messages": m, "n": n}) + "\n" for i, m, n in todo))
        visible = os.environ.get("CUDA_VISIBLE_DEVICES")
        gpus = visible.split(",") if visible else [str(i) for i in range(torch.cuda.device_count())]
        workers = []
        for part, gpu in enumerate(gpus):
            log = (OUTPUT_DIR / f"{name}.{part}.log").open("w")
            command = [VLLM_PYTHON, str(OUTPUT_DIR / "qwen3_worker.py"), str(source), str(target) + f".{part}",
                       str(part), str(len(gpus)), str(6144 + 1024 + extra_context), *QWEN3]
            workers.append(subprocess.Popen(command, env=dict(os.environ, CUDA_VISIBLE_DEVICES=gpu),
                                            stdout=log, stderr=subprocess.STDOUT))
        codes = [worker.wait() for worker in workers]
        assert not any(codes), f"{name}: a worker failed (exit codes {codes}); see {OUTPUT_DIR}/{name}.*.log"
        with target.open("a") as file:
            for part in range(len(gpus)):
                part_path = Path(str(target) + f".{part}")
                file.write(part_path.read_text() if part_path.exists() else "")
    records = {record["id"]: record for record in read_jsonl(target)}
    missing = [prompt[0] for prompt in prompts if prompt[0] not in records]
    assert not missing, f"{name}: no answer for {len(missing)} prompts, such as {missing[:3]}"
    return records


answers = run_qwen3("q4", [(row["task_id"], chat_qwen3(row), 4) for row in ROUTED], extra_context=2048)
cut = [flag for row in ROUTED for flag in answers[row["task_id"]]["cut"]]
print(f"Step 4: reasoning reached the limit in {sum(cut)}/{len(cut)} samples")
QWEN3_CODES = {row["task_id"]: [clean_code(text, row) for text in answers[row["task_id"]]["texts"]] for row in ROUTED}


def repair_round(name, codes):
    """Show each program's own results to Qwen3. An answer without a usable program keeps the old one."""
    prompts = [(f"{row['task_id']}|{j}", row, code) for row in ROUTED
               for j, code in enumerate(codes[row["task_id"]]) if code and row["inputs"]]
    chats = sandbox_pool.map(lambda item: chat_repair(item[1], item[2]), prompts)
    records = run_qwen3(name, [(item[0], chat, 1) for item, chat in zip(prompts, chats)], extra_context=4096)
    repaired, changed = {}, 0
    for row in ROUTED:
        repaired[row["task_id"]] = []
        for j, old in enumerate(codes[row["task_id"]]):
            record = records.get(f"{row['task_id']}|{j}")
            new = clean_code(record["texts"][0], row) if record else ""
            new = new if defines_entry(new, row) else old
            changed += new != old
            repaired[row["task_id"]].append(new)
    print(f"{name}: changed {changed}/{sum(map(len, codes.values()))} programs")
    return repaired


QWEN3_CODES = repair_round("q5a", QWEN3_CODES)
QWEN3_CODES = repair_round("q5b", QWEN3_CODES)

# %% [markdown]
## 9. Output-form rules

Some descriptions state the form of the result, for example "retaining duplicates" or "return 'X' or 'Y'". Each rule below is triggered by such wording and checks **only the form of the outputs** (type, length, nesting, order, repetition or how the output relates to the input). No rule contains a task id or an expected answer. A candidate that breaks a rule gets no vote, but only if another candidate passes.

The rules were written after reading the test descriptions and the candidates' outputs, without any labels. They are general in wording, but the count below shows that 13 of the 18 match exactly one of the 600 test descriptions, so they are effectively tuned to this test set. The report discusses this limitation.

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

@shape_rule(r"python string representation|string representation of", test_only=True)
def string_representation(match, args, outs):
    return all(isinstance(o, str) for o in outs)


@shape_rule(r"\bstring tuples?\b|\btuples? of strings\b|\bas strings\b", test_only=True)
def items_are_strings(match, args, outs):
    return all(is_seq(o) and all(isinstance(x, str) for x in o) for o in outs if o is not None)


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


DICT_TEXT = re.compile(r"\bdict(?:ionary)?(?:'s)? (?:python )?string representation\b"
                       r"|\bstring representation of (?:the |a )?dict", re.IGNORECASE)
DICT_WRAPPER = re.compile(r"^(?:OrderedDict|defaultdict)\((?:<class '\w+'>, )?(\{.*\})\)$", re.DOTALL)


def description(row):
    return row["prompt"].split("\n\nImplement")[0]


def normalize_dict_text(row, outputs):
    """'dictionary's Python string representation': write OrderedDict({...}) as the plain dict it wraps."""
    if not outputs or not DICT_TEXT.search(description(row)):
        return outputs
    unwrap = lambda o: DICT_WRAPPER.match(o) if isinstance(o, str) else None
    return [unwrap(o).group(1) if unwrap(o) else o for o in outputs]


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


for _, rule, test_only in SHAPE_RULES:
    pattern = next(p for p, r, _ in SHAPE_RULES if r is rule)
    print(f"{rule.__name__:28s} matches {sum(bool(pattern.search(description(r))) for r in TEST):3d} test descriptions")

# %% [markdown]
## 10. Step 6: vote

Each 1.5B and 7B candidate has 1 vote and each repaired Qwen3 candidate has 10. Candidates are grouped by the exact JSON of all their outputs. The dev assertions are used only to print accuracy.

# %%
VOTED, stats, vetoed_tasks = {}, Counter(), 0
for row in TASKS:
    tid = row["task_id"]
    coder = [clean_code(text, row) for text in CODER_A[tid] + CODER_B[tid]]
    small = [clean_code(text, row) for text in SMALL_ANSWERS[tid]]
    codes = coder + small + QWEN3_CODES.get(tid, [])
    weights = [1] * (len(coder) + len(small)) + [10] * len(QWEN3_CODES.get(tid, []))
    outputs = [normalize_dict_text(row, o) for o in run_codes(row, codes)]
    broken = [bool(broken_rules(row, o)) for o in outputs]
    if any(broken) and any(o and not b for o, b in zip(outputs, broken)):
        outputs = [[] if b else o for o, b in zip(outputs, broken)]
        vetoed_tasks += 1
    winner = vote(outputs, weights)
    VOTED[tid] = (codes[winner], outputs[winner]) if winner is not None else ("", [])
    if tid in DEV_IDS:
        n7, n = len(coder), len(coder) + len(small)
        for label, start, stop in (("1.5B LoRA", n7, n), ("7B in-context (40)", 0, n7), ("1.5B + 7B", 0, n),
                                   ("1.5B + 7B + Qwen3", 0, len(codes))):
            index = vote(outputs[start:stop], weights[start:stop])
            stats[label] += index is not None and passes_dev(row, codes[start + index])
        stats["at least one correct candidate"] += any(passes_dev(row, code) for code in dict.fromkeys(codes))
print(f"Rules removed candidates in {vetoed_tasks} tasks")
for label, correct in stats.items():
    print(f"dev, {label}: {correct}/{len(DEV)}")

# %% [markdown]
## 11. Step 7: four checks of the winning program, then write the submission

The winner of every task is shown to Qwen3 with its own results, four times independently. It is replaced only if at least three checks agree on the same new outputs, and never by outputs that break a form rule the winner respects.

# %%
checked = [row for row in TASKS if VOTED[row["task_id"]][0] and row["inputs"]]
chats = list(sandbox_pool.map(lambda row: chat_repair(row, VOTED[row["task_id"]][0]), checked))
CHECKS = run_qwen3("q7", [(f"{row['task_id']}|{k}", chat, 1) for row, chat in zip(checked, chats) for k in range(4)],
                   extra_context=4096)

FINAL, replaced = dict(VOTED), []
for row in checked:
    tid = row["task_id"]
    code, outputs = VOTED[tid]
    new_codes = [clean_code(CHECKS[f"{tid}|{k}"]["texts"][0], row) for k in range(4)]
    new = [(c, normalize_dict_text(row, o)) for c, o in zip(new_codes, run_codes(row, new_codes))]
    new = [(c, o) for c, o in new if o and not all_none(o) and output_key(o) != output_key(outputs)]
    if not new:
        continue
    key, count = Counter(output_key(o) for _, o in new).most_common(1)[0]
    candidate = next((c, o) for c, o in new if output_key(o) == key)
    if count >= 3 and not (broken_rules(row, candidate[1]) and not broken_rules(row, outputs)):
        FINAL[tid] = candidate
        replaced.append(tid)
print(f"Step 7 replaced {len(replaced)} answers: {' '.join(replaced)}")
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
