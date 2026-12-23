"""Idea Y2: search step. Tasks whose wording asks for the minimum number of operations (swaps, moves, jumps, additions ...): the model writes only
start / neighbours / is_goal / impossible, and one fixed breadth-first search (LOOP) counts the operations. Same prompt and loop for every
matching task. search80.py cpu [MINUTES] (7B, float32, rounds of 4 programs per task). Written with Claude."""
import json, os, re, sys, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
O = Path(__file__).resolve().parents[1]; R = O.parent; H = O / "v77nb"
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(R / "data"), HW4_OUTPUT_DIR=str(O / "v80/tmp"), HF_HUB_OFFLINE="1"); os.environ.pop("HW4_REUSE_DIR", None)
g = {"__name__": "nb"}
for c in re.split(r"(?m)^# %%", (H / "nb77_src.py").read_text())[1:]:
    if c.startswith(" [markdown]"): continue
    if "def sample_coder(" in c: break
    exec(c, g)
RX = re.compile(r"\b(min(imum)?|fewest|least|smallest)\b[^.]*\b(swaps?|operations?|moves?|steps?|jumps?|additions?|flips?|removals?|insertions?|deletions?|rotations?|changes?)\b", re.I)
RW = json.load(open(O / "val63/rewrites.json")); rows = {}
for r in g["TRAIN"] + g["DEV"] + g["TASKS"]:
    d = r["prompt"].split("\n\nImplement")[0]; d = "Write a function to " + re.sub(r"^Write a (python )?function to ", "", RW[r["task_id"]]) if r["task_id"] in RW and r.get("code") else d
    if RX.search(d): rows[r["task_id"]] = (r, " ".join(d.split()), re.search(r"def (\w+)\((.*?)\)", r["prompt"] + (r.get("code") or "")))
ASK = """{d}

{sig}

Do not look for a formula. A breadth-first search that counts the operations is already written. Write only these four functions, in one Python code block, and do not call them:

def start({args}): return the initial state. A state is a tuple that holds everything one operation can change, plus any fixed values the functions below need.
def neighbours(state): return a list of all states that exactly one operation can produce. Try every possible choice.
def is_goal(state, count): return True if the task is solved in this state after count operations.
def impossible(): return the value the description gives when the goal cannot be reached."""
LOOP = '''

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
FOUR = ("start", "neighbours", "is_goal", "impossible")
def program(text, name, args=""):
    m = re.search(r"```(?:python)?\s*\n(.*?)(```|\Z)", text.split("</think>")[-1], re.S); code = m.group(1) if m else text
    names = tuple("_" if x in FOUR or re.search(rf"\b{x}\(", code) else x for x in re.findall(r"(\w+)\s*(?:[:=][^,]*)?(?:,|$)", args))
    return code + LOOP.replace("{name}", name).replace("{names}", repr(names)) if all(re.search(rf"def {f}\(", code) for f in FOUR) else ""
def run(t, text):
    r, _, sig = rows[t]; c = program(text, sig.group(1), sig.group(2)); o = g["collect_outputs"](r, c) if c else None
    if o:  # a search that never reaches the goal, or needs no operation, on every input says nothing about the task
        z = g["collect_outputs"](dict(r, inputs=["()"], entry_point="impossible"), c)
        if all(json.dumps(x) == "0" for x in o) or z and all(json.dumps(x) == json.dumps(z[0]) for x in o): return ""
    return g["output_key"](o) if o else ""
def prompt(t): return ASK.format(d=rows[t][1], sig=rows[t][2].group(0) + ":", args=rows[t][2].group(2))
def report(res, out):
    with ThreadPoolExecutor(12) as ex: keys = list(ex.map(lambda x: [run(x[0], s) for s in x[1]], res))
    with open(out, "a") as f:
        for (t, xs), k in zip(res, keys):
            f.write(json.dumps({"task_id": t, "samples": xs, "outputs": k}) + "\n"); ref = [i for i in k if i and rows[t][0].get("code")]
            print(t, dict(Counter(i or "error" for i in k).most_common(5)), flush=True)
def evaluate(samples, out):
    """run saved answers {task: [text, ...]} again and save them with their outputs"""
    tmp = str(out) + ".tmp"; open(tmp, "w").close(); report(list(samples.items()), tmp); os.replace(tmp, out)
if __name__ == "__main__" and sys.argv[1] == "prep":  # input for q47.py (Qwen3-8B, thinking), 8 programs per task
    open(sys.argv[2], "w").write("".join(json.dumps({"id": t, "messages": [{"role": "user", "content": prompt(t)}], "n": 8}) + "\n" for t in rows)); print("wrote", sys.argv[2], len(rows), "prompts")
if __name__ == "__main__" and sys.argv[1] == "eval":  # eval IN.jsonl OUT.jsonl ; IN from q47.py {id, texts} or from this script {task_id, samples}
    S = {}
    for x in map(json.loads, open(sys.argv[2])): S.setdefault(x.get("id", x.get("task_id")), []).extend(x.get("texts", x.get("samples")))
    evaluate(S, sys.argv[3])
if __name__ == "__main__" and sys.argv[1] == "cpu":
    LEFT = float(sys.argv[2]) * 60 if len(sys.argv) > 2 else 960; OUT = O / "v78/search80_cpu.jsonl"; print(len(rows), "tasks:", " ".join(t[5:] for t in rows), flush=True)
    os.environ["CUDA_VISIBLE_DEVICES"] = ""; import torch; from transformers import AutoModelForCausalLM, AutoTokenizer
    torch.set_num_threads(20); torch.manual_seed(2026); N = "Qwen/Qwen2.5-Coder-7B-Instruct"; t0 = time.time(); n = 4; last = 0
    tok = AutoTokenizer.from_pretrained(N, padding_side="left"); model = AutoModelForCausalLM.from_pretrained(N, dtype=torch.float32, low_cpu_mem_usage=True).eval(); ids = list(rows)
    for k in range(2):
        if k and time.time() - t0 + last > LEFT: print("no time for round", k + 1); break
        s = time.time(); P = [tok.apply_chat_template([{"role": "user", "content": prompt(t)}], tokenize=False, add_generation_prompt=True) for t in ids for _ in range(n)]; e = tok(P, return_tensors="pt", padding=True)
        with torch.inference_mode(): y = model.generate(**e, do_sample=True, temperature=0.8, top_p=0.95, max_new_tokens=330, pad_token_id=tok.pad_token_id)
        T = tok.batch_decode(y[:, e["input_ids"].shape[1]:], skip_special_tokens=True); last = time.time() - s; print(f"round {k + 1}: {len(P)} answers in {last:.0f} s", flush=True); report([(t, T[i * n: i * n + n]) for i, t in enumerate(ids)], OUT)
    print("done")
