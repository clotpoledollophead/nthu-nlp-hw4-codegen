"""V47 shared pieces (REPRODUCE.md, 12-21 version): data, prompts, Jaccard shots, per-call execution results.
Runs in .venv5 (needs the notebook's wasi sandbox). q47.py (vLLM venv) only sees the prompt files written from here."""
# Generative AI usage: written with help from Claude (Anthropic).
import ast, json, os, re
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
V47 = ROOT / "outputs-47" / "v47"
os.environ.setdefault("HW4_DATA_DIR", str(ROOT / "data")); os.environ.setdefault("HW4_OUTPUT_DIR", "/tmp")
_nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text())
_src = lambda i: "".join(_nb["cells"][i]["source"])
g = {}; exec(_src(3), g); exec(_src(9), g); exec(_src(10), g); exec(_src(12).split("\n\ndef report")[0], g)

TRAIN = list(g["train_rows"])   # 103, file order
DEV = list(g["dev_rows"])       # 31
TEST = list(g["questions"])     # 600, sample_submission order
for r in TRAIN + DEV:
    r["inputs"] = g["assert_inputs"](r)  # call arguments only, never the expected values
TASKS = DEV + TEST               # 631
# V76 (HW4_SLOW=1): a program that returns nothing within the normal limits (2 s and 1e8 fuel for all calls of a task together)
# is run once more with larger ones. Only the answers are submitted, so a slow but correct program is as good as a fast one.
SLOW = bool(os.environ.get("HW4_SLOW"))
BIG = dict(deadline_s=20.0, fuel=5_000_000_000, memory_bytes=512 * 1024 * 1024, output_bytes=512 * 1024)
if SLOW:
    _collect = g["collect_outputs"]

    def collect_outputs(row, answer):
        v = _collect(row, answer)
        if v or not answer or not row["inputs"]:
            return v
        res = g["run_in_sandbox"](["-c", g["ANSWER_RUNNER"], json.dumps([answer, row["entry_point"], row["inputs"]], ensure_ascii=True)], **BIG)
        if res.exit_code != 0 or res.trapped or res.truncated:
            return []
        try:
            v = json.loads(res.stdout)
        except (ValueError, RecursionError):
            return []
        return v if type(v) is list and len(v) == len(row["inputs"]) else []
    g["collect_outputs"] = collect_outputs
if os.environ.get("HW4_CLARIFY"):  # V69: general wording fixes on the task prompts (clarify69.py)
    LEVEL = int(os.environ["HW4_CLARIFY"])  # 1 = V69 (clarify69), 70 / 71 = V70 / V71 (clarify70)
    from clarify69 import clarify
    if LEVEL > 1:
        from functools import partial
        from clarify70 import clarify; clarify = partial(clarify, level=LEVEL)
    for r in TEST + DEV:
        r["clarified"] = clarify(r["prompt"]) != r["prompt"]; r["prompt"] = clarify(r["prompt"])

SYSTEM = ("Return only concise Python source. Define the requested function with its exact name. Include any "
          "required standard-library imports. Follow all rules and edge cases. Do not include a docstring, test or "
          "explanation.")
Q3_TAIL = ("Write the complete Python function `{entry}`. Follow every detail of the description exactly (return value "
           "and type, ordering, bounds, edge cases). Give the final code in one ```python block with the imports it "
           "needs and no tests or examples.")
FIX_USER = ("Below are the values that your function returned when it was run on the calls above. They come from your "
            "code, not from the task: they are not expected answers and may be wrong.\n{results}\n\n"
            "First, ignoring these values, your code and the function name, work out from the task description alone "
            "what each call should return: the value, its type and format. Then compare that with the value your "
            "function returned. If any of them differs from what the description asks for, find the cause and fix the "
            "function. If all of them match, keep the function as it is. Give the final code in one ```python block "
            "with the imports it needs and no tests or examples.")


def cut(s, n=300):
    return s if len(s) <= n else s[:n] + " ..."


def calls(r):
    """Up to 5 call lines f(args) from the task's inputs (test) or the assert arguments (dev); 300-char cap."""
    out = []
    for s in (r.get("inputs") or [])[:5]:
        try:
            t = ast.parse(s, mode="eval").body
            a = ", ".join(ast.unparse(e) for e in t.elts) if isinstance(t, ast.Tuple) else ast.unparse(t)
        except SyntaxError:
            a = s
        out.append(cut(f"{r['entry_point']}({a})"))
    return out


def with_calls(r):
    c = calls(r)
    return r["prompt"].rstrip("\n") + ("\n\nIt will be called like this (results not shown):\n" + "\n".join(c) if c else "")


WORDS = lambda s: set(re.findall(r"[a-z]+", s.lower()))
_POOL_TEST = TRAIN + DEV  # train in file order, then dev

# E-val (12-22): test-style validation set. HW4_VAL=rewrites.json (task_id -> one-sentence description, written by
# Qwen3-8B from the provided train/dev data only) turns the 103 train + 31 dev tasks, with rewritten descriptions and
# their own asserts, into the task list (as DEV, so every script scores them with passes_dev); TEST is empty.
VAL_MODE = bool(os.environ.get("HW4_VAL"))
if VAL_MODE:
    _rw = json.loads(Path(os.environ["HW4_VAL"]).read_text())
    _val = []
    for _r in TRAIN + DEV:
        if _r["task_id"] in _rw:
            _v = dict(_r)
            _v["orig_prompt"] = _r["prompt"]
            _v["prompt"] = _rw[_r["task_id"]].strip() + "\n\nImplement this Python function:" + _r["prompt"].split("Implement this Python function:", 1)[1]
            _val.append(_v)
    DEV, TEST = _val, []
    TASKS = DEV


def shots(r):
    """Jaccard 3 shots: dev tasks from train only, test tasks from train + dev; never the task itself; ties keep pool
    order; most similar first."""
    pool = _POOL_TEST if VAL_MODE else (TRAIN if r in DEV else _POOL_TEST)  # E-val: original-wording pool, minus self
    w = WORDS(r["prompt"])
    sc = [(len(w & WORDS(t["prompt"])) / max(len(w | WORDS(t["prompt"])), 1), i, t)
          for i, t in enumerate(pool) if t["task_id"] != r["task_id"]]
    sc.sort(key=lambda x: (-x[0], x[1]))
    return [t for _, _, t in sc[:3]]


def fence(code):
    return "```python\n" + code.rstrip() + "\n```"


def chat_15b(r):
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": r["prompt"]}]


def chat_7b(r):
    m = [{"role": "system", "content": SYSTEM}]
    for s in shots(r):
        m += [{"role": "user", "content": with_calls(s)}, {"role": "assistant", "content": fence(s["code"])}]
    return m + [{"role": "user", "content": with_calls(r)}]


def q3_user(r):
    return with_calls(r) + "\n\n" + Q3_TAIL.format(entry=r["entry_point"])


def chat_q3(r):
    return [{"role": "user", "content": q3_user(r)}]


CALL_RUNNER = r'''
import ast, contextlib, json, sys
class Quiet:
    def write(self, t): return len(t)
    def flush(self): pass
def main(payload):
    source, entry, args = payload
    ns = {"__name__": "__submission__"}
    emit = sys.stdout.write
    q = Quiet()
    try:
        with contextlib.redirect_stdout(q), contextlib.redirect_stderr(q):
            exec(compile(source, "<submission>", "exec", dont_inherit=True), ns)
        f = ns[entry]
    except BaseException as e:
        emit(json.dumps({"load": type(e).__name__ + ": " + str(e)}) + "\n"); sys.stdout.flush(); return
    for a in args:
        try:
            with contextlib.redirect_stdout(q), contextlib.redirect_stderr(q):
                v = f(*ast.literal_eval(a))
            emit(json.dumps({"ok": repr(v)}) + "\n")
        except BaseException as e:
            emit(json.dumps({"err": type(e).__name__ + ": " + str(e)}) + "\n")
        sys.stdout.flush()
main(json.loads(sys.argv[1]))
'''


def call_results(r, code):
    """Execution results on the listed calls (up to 5), one line per call, in REPRODUCE.md's format."""
    cl, args = calls(r), (r.get("inputs") or [])[:5]
    lines = []
    if code:
        res = g["run_in_sandbox"](["-c", CALL_RUNNER, json.dumps([code, r["entry_point"], args])], deadline_s=2.0,
                                  fuel=100_000_000, memory_bytes=256 * 1024 * 1024, output_bytes=512 * 1024)
        for l in (res.stdout or "").splitlines():
            try: lines.append(json.loads(l))
            except Exception: break
        if SLOW and len(lines) < len(args) and not (lines and "load" in lines[0]):  # V76: larger limits here too
            res = g["run_in_sandbox"](["-c", CALL_RUNNER, json.dumps([code, r["entry_point"], args])], **BIG)
            more = []
            for l in (res.stdout or "").splitlines():
                try: more.append(json.loads(l))
                except Exception: break
            lines = more if len(more) > len(lines) else lines
    if lines and "load" in lines[0]:
        return "\n".join(f"{c} raises {cut(lines[0]['load'])}" for c in cl)
    out = []
    for i, c in enumerate(cl):
        if i < len(lines):
            x = lines[i]
            out.append(f"{c} -> {cut(x['ok'])}" if "ok" in x else f"{c} raises {cut(x['err'])}")
        else:
            out.append(f"{c} gives no result within the time and memory limits")
    return "\n".join(out)


def chat_fix(r, code):
    """Steps 5 and 7: the step-4 user message, the program as the assistant's answer, then its execution results."""
    return [{"role": "user", "content": q3_user(r)}, {"role": "assistant", "content": fence(code)},
            {"role": "user", "content": FIX_USER.format(results=call_results(r, code))}]


def has_program(text, r):
    code = g["clean_code"](text, r)
    return bool(re.search(rf"(?m)^def[ \t]+{re.escape(r['entry_point'])}\s*\(", code)), code


def key(values):
    """Group key of one candidate's outputs: the exact JSON (sort_keys), as REPRODUCE.md says."""
    return json.dumps(values, sort_keys=True)


def vote_exact(outs):
    """Index of the winner (first member of the largest group; ties -> earlier group); failed ([]) skipped."""
    c, first = {}, {}
    for i, o in enumerate(outs):
        if o:
            k = key(o); c[k] = c.get(k, 0) + 1; first.setdefault(k, i)
    if not c:
        return 0
    return first[max(c, key=lambda k: (c[k], -first[k]))]
