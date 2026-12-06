"""E66: execution-feedback repair for tasks where no V21 candidate runs on the task's inputs.
Such tasks score 0 in V21 (the submission has []), so changing them can only help.
For each such task: the first candidate, the call that failed and its error message go back to the model as a
second user turn; the model writes a fixed function (1 greedy + 8 samples, Seed-Coder first, then Coder-7B),
and the usual execution vote picks among the repaired answers.
Tasks: the 600 test tasks (V21 candidates in outputs-v21/candidates-21.jsonl) and, as a check, the 131 labelled
tasks (V21 candidates in outputs-26/ev26.json). For the labelled tasks also those with <= 9/18 runnable candidates
are repaired, only to measure how often repair gives a correct answer (not used for the test submission).
Usage: repair30.py <model tag: seed-coder-8b | coder-7b>   (one model per process; then repair30.py vote)
"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, os, sys
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen"); OUT = ROOT / "outputs-30"
os.environ["HW4_DATA_DIR"] = str(ROOT / "data"); os.environ["HW4_OUTPUT_DIR"] = str(OUT)
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538.ipynb").read_text()); g = {}
src = lambda i: "".join(nb["cells"][i]["source"])
for i in (3, 5, 9, 10):
    exec(src(i), g)
nb3 = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text())
exec("".join(nb3["cells"][12]["source"]).split("\n\ndef report")[0], g)  # passes_dev, assert_inputs

ERROR_RUNNER = """
import ast, json, sys, contextlib
class Quiet:
    def write(self, text): return len(text)
    def flush(self): pass
source, entry, args = json.loads(sys.argv[1])
ns = {"__name__": "__submission__"}
msg = ""
with contextlib.redirect_stdout(Quiet()), contextlib.redirect_stderr(Quiet()):
    try:
        exec(compile(source, "<submission>", "exec", dont_inherit=True), ns)
        fn = ns[entry]
        for i, a in enumerate(args):
            try:
                r = fn(*ast.literal_eval(a))
            except Exception as e:
                msg = f"call {i + 1} raised {type(e).__name__}: {e}"
                break
            try:
                json.dumps(r, allow_nan=False)
            except Exception:
                msg = (f"call {i + 1} returned {type(r).__name__} {repr(r)[:80]}, which is not plain data "
                       "(use numbers, strings, lists, tuples, dicts, sets, bools or None)")
                break
    except Exception as e:
        msg = f"defining the function raised {type(e).__name__}: {e}"
sys.stdout.write(json.dumps(msg[:300]))
"""


def error_of(row, code):
    res = g["run_in_sandbox"](["-c", ERROR_RUNNER, json.dumps([code, row["entry_point"], row["inputs"]])],
                              deadline_s=2.0, fuel=100_000_000, memory_bytes=256 * 1024 * 1024, output_bytes=65536)
    if res.exit_code != 0 or res.trapped:
        return "the call did not finish (time or memory limit)"
    try:
        return json.loads(res.stdout) or "the call returned a value that could not be read"
    except ValueError:
        return "the call returned a value that could not be read"


def call_text(row, a):
    inner = a.strip()[1:-1].strip().rstrip(",")
    return f"{row['entry_point']}({inner})"


def repair_messages(row, code):
    calls = "\n".join(call_text(row, a) for a in row["inputs"])
    fb = (f"Your function fails on the real calls. The tests call it like this:\n```python\n{calls}\n```\n"
          f"Error: {error_of(row, code)}\n"
          "Look at the argument types in these calls, which may differ from the description. "
          "Rewrite the function so it works for these calls and still does what the description asks. "
          "Return only the corrected Python source.")
    return g["chat_messages"](row) + [{"role": "assistant", "content": g["format_answer"](code)},
                                     {"role": "user", "content": fb}]


def tasks():
    """(split, row, first code) for every task that gets repaired."""
    out = []
    test = {r["task_id"]: r for r in g["questions"]}
    for c in map(json.loads, open(ROOT / "outputs-v21/candidates-21.jsonl")):
        if not any(c["ok"]):
            out.append(("test", test[c["task_id"]], c["codes"][0]))
    ev = json.loads((ROOT / "outputs-26/ev26.json").read_text())
    lab = {r["task_id"]: r for r in g["dev_rows"] + g["train_rows"]}
    seed = {x["task_id"]: x for x in map(json.loads, open(ROOT / "outputs-21/raw-21_seed-coder-8b.jsonl"))}
    for t, e in ev.items():
        if e["inputs"] and sum(o is not None for o in e["out"]) <= 9:
            row = dict(lab[t], inputs=e["inputs"])
            # V21 order: 0 Seed greedy, 1 7B greedy, 2-9 Seed samples; repair the first Seed answer that fails.
            texts = {0: seed[t]["greedy"][0], **{2 + j: a for j, a in enumerate(seed[t]["samples"])}}
            j = next((j for j in sorted(texts) if e["out"][j] is None), 0)
            out.append(("label", row, g["clean_code"](texts[j], row)))
    return out


if sys.argv[1] != "vote":
    tag = sys.argv[1]
    spec = next(s for s in g["MODEL_SPECS"] if s["tag"] == tag)
    model, tok = g["load_model"](spec)
    import torch
    torch.manual_seed(g["SEED"])
    res = {}
    for split, row, code in tasks():
        msgs = repair_messages(row, code)
        prompt = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        batch = tok([prompt], add_special_tokens=False, return_tensors="pt").to(model.device)
        with torch.inference_mode():
            gr = model.generate(**batch)
            sm = model.generate(**batch, do_sample=True, num_return_sequences=8, **spec["sampling"])
        dec = lambda t: tok.batch_decode(t[:, batch.input_ids.shape[1]:], skip_special_tokens=True)
        res[row["task_id"]] = {"split": split, "feedback": msgs[-1]["content"], "greedy": dec(gr), "samples": dec(sm)}
        print(row["task_id"], split, "|", msgs[-1]["content"].split("Error: ")[1].split("\n")[0][:120], flush=True)
    (OUT / f"repair30_{tag}.json").write_text(json.dumps(res, indent=1))
    sys.exit()

# Vote over the repaired answers (Seed greedy, 7B greedy, Seed samples, 7B samples, as in V21).
R = {t: json.loads((OUT / f"repair30_{t}.json").read_text()) for t in ("seed-coder-8b", "coder-7b")}
lines = []
for split, row, code in tasks():
    t = row["task_id"]; s, c = R["seed-coder-8b"][t], R["coder-7b"][t]
    raws = s["greedy"] + c["greedy"] + s["samples"] + c["samples"]
    codes, outs = g["run_candidates"](row, raws)
    w, v = g["vote"](outs)
    line = f"{split:5s} {t:10s} runnable {sum(bool(o) for o in outs):2d}/18 winner group {v:2d}"
    if split == "label":
        oks = [g["passes_dev"](row, cd) for cd in codes]
        line += f" | vote correct {oks[w]} | any correct {any(oks)}"
    else:
        line += f" | outputs {json.dumps(outs[w])[:100]}"
        line += f"\n      code: {codes[w].strip()[:300]!r}"
    lines.append(line)
print("\n".join(lines)); (OUT / "repair30.log").write_text("\n".join(lines) + "\n")
