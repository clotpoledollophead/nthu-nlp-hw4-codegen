"""Idea Y: for "minimum number of operations" tasks ask the 7B for a breadth-first search over states (one operation at a time) instead of a
formula. General rule: the wording decides which tasks (12 of 734 match). CPU run for the other matching tasks in rounds of 2 (after the pilot bfs79.py). Written with Claude."""
import json, os, re, sys, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
O = Path(__file__).resolve().parents[1]; R = O.parent; H = O / "v77nb"; OUT = O / "v78/bfs80.jsonl"
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(R / "data"), HW4_OUTPUT_DIR="/tmp/claude-1037/s/880155380459/scratchpad/bfs80", CUDA_VISIBLE_DEVICES="", HF_HUB_OFFLINE="1"); os.environ.pop("HW4_REUSE_DIR", None)
g = {"__name__": "nb"}
for c in re.split(r"(?m)^# %%", (H / "nb77_src.py").read_text())[1:]:
    if c.startswith(" [markdown]"): continue
    if "def sample_coder(" in c: break
    exec(c, g)
RX = re.compile(r"\b(min(imum)?|fewest|least|smallest)\b[^.]*\b(swaps?|operations?|moves?|steps?|jumps?|additions?|flips?|removals?|insertions?|deletions?|rotations?|changes?|cost|coins?|squares|number of)\b", re.I)
RW = json.load(open(O / "val63/rewrites.json")); rows = {}
for r in g["TRAIN"] + g["DEV"] + g["TASKS"]:
    d, tail = r["prompt"].split("\n\nImplement")[0], r["prompt"]; d = "Write a function to " + re.sub(r"^Write a (python )?function to ", "", RW[r["task_id"]]) if r["task_id"] in RW and r.get("code") else d
    if RX.search(d): rows[r["task_id"]] = (r, " ".join(d.split()), re.search(r"def \w+\(.*?\)", tail + (r.get("code") or "")).group(0))
print(len(rows), "tasks match:", " ".join(t[5:] for t in rows), flush=True)
ASK = """{d}

{sig}:

Do not look for a formula or a greedy shortcut. Solve it by breadth-first search over states:
1. A state is a tuple holding everything that one operation can change.
2. From a state, generate every state that exactly one operation can produce, trying all possible choices.
3. Start from the state given by the arguments and search level by level, remembering visited states.
4. Return the number of operations when the goal state is reached. If no unvisited state is left, return the value the description gives for the impossible case.
Return only the complete function in one Python code block."""
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
torch.set_num_threads(20); torch.manual_seed(2027); N = "Qwen/Qwen2.5-Coder-7B-Instruct"; t0 = time.time()
tok = AutoTokenizer.from_pretrained(N, padding_side="left"); model = AutoModelForCausalLM.from_pretrained(N, dtype=torch.float32, low_cpu_mem_usage=True).eval(); print(f"loaded in {time.time() - t0:.0f} s", flush=True)
def ask(ids, n):
    P = [tok.apply_chat_template([{"role": "user", "content": ASK.format(d=rows[t][1], sig=rows[t][2])}], tokenize=False, add_generation_prompt=True) for t in ids for _ in range(n)]
    e = tok(P, return_tensors="pt", padding=True); s = time.time()
    with torch.inference_mode(): y = model.generate(**e, do_sample=True, temperature=0.8, top_p=0.95, max_new_tokens=420, pad_token_id=tok.pad_token_id)
    T = tok.batch_decode(y[:, e["input_ids"].shape[1]:], skip_special_tokens=True); print(f"{len(P)} answers in {time.time() - s:.0f} s", flush=True); return [(t, T[i * n: i * n + n]) for i, t in enumerate(ids)]
def report(res):
    for t, xs in res:
        r = rows[t][0]; codes = [g["clean_code"](x, r) for x in xs]; outs = [g["collect_outputs"](r, c) if c else None for c in codes]
        c = Counter(g["output_key"](o) if o else "error" for o in outs); print(t, dict(c.most_common(5)), "| right", sum(g["passes_dev"](r, c) for c in codes if c) if r.get("code") else "-", flush=True)
        open(OUT, "a").write(json.dumps({"task_id": t, "samples": xs, "outputs": [g["output_key"](o) if o else "" for o in outs]}) + "\n")
LEFT = int(os.environ.get("MINUTES", "14")) * 60; rest = [t for t in rows if t != "MBPP/838"]; rest.sort(key=lambda t: rows[t][0].get("code") is not None); B = int(os.environ.get("ROUND", "2"))
for k in range(0, 8, B):  # every round adds B programs for each of the other tasks, so an interrupted run still leaves equal counts
    if k and time.time() - t0 + last > LEFT: print("stopped after", k, "programs per task: not enough time for another round"); break
    s = time.time(); report(ask(rest, B)); last = time.time() - s
print("done", f"{time.time() - t0:.0f} s")
