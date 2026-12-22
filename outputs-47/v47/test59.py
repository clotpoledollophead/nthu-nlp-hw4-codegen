"""V59: Qwen3-8B designs extra test cases from the task description, then a repair round shows each Qwen3 candidate its
results on them (and on the task's own calls) and asks it to recheck against the description.

  tests  SRC DST : DST/t_in.jsonl, one prompt per routed task (ids = task ids): the description with its calls, asking
                   for 5 `assert f(...) == expected` lines worked out from the description only (no function).
  repair SRC DST : parse DST/t_out.jsonl; each Qwen3 candidate of SRC (step-5 answer if it has a program, else step 4,
                   as vote47 builds it) is run on the tests; candidates that differ on at least one test get a repair
                   prompt (DST/q5_in.jsonl, ids tid|j); DST/q4_out.jsonl holds the current candidates fenced, so ids with
                   no repair keep them.
The tests never decide anything by themselves: they are only shown to the model as possibly wrong hints.
Usage: python test59.py tests|repair SRC DST"""
# Generative AI usage: written with help from Claude (Anthropic).
import ast, json, math, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common47 import g, TASKS, CALL_RUNNER, FIX_USER, cut, with_calls, q3_user, fence, has_program, call_results

cmd, SRC, DST = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]); DST.mkdir(exist_ok=True)
BY = {r["task_id"]: r for r in TASKS}
J = lambda p: [json.loads(l) for l in open(p)]
W = lambda p, rows: open(p, "w").write("".join(json.dumps(x) + "\n" for x in rows))
NT = 5
T_TAIL = ("Do not write the function. Instead, design {n} additional test cases for `{entry}` that check the details "
          "of the description above: edge cases, bounds, ordering, and the exact return type and format. Work out each "
          "expected value carefully from the description alone. Give them in one ```python block, one per line, each "
          "as `assert {entry}(...) == expected` with only literal arguments and a literal expected value.")
HINT = ("\n\nThese extra test cases were written from the task description in a separate pass. Their expected values may also be "
        "wrong, so use a difference only as a reason to recheck the description, not as the answer:\n{tests}")


def parse_tests(text, r):
    """'assert f(args) == expected' lines -> [(call_str, args_tuple_str, expected_value)] (literals only, max NT)."""
    out = []
    text = text.split("</think>")[-1]
    blocks = re.findall(r"```(?:python)?[^\n]*\n(.*?)```", text, re.S)
    for line in ("\n".join(blocks) or text).splitlines():
        line = line.strip()
        if not line.startswith("assert "):
            continue
        try:
            t = ast.parse(line).body[0].test
            if not (isinstance(t, ast.Compare) and len(t.ops) == 1 and isinstance(t.ops[0], ast.Eq)):
                continue
            c = t.left
            if not (isinstance(c, ast.Call) and isinstance(c.func, ast.Name) and c.func.id == r["entry_point"]) or c.keywords:
                continue
            args = tuple(ast.literal_eval(a) for a in c.args); exp = ast.literal_eval(t.comparators[0])
        except Exception:
            continue
        a = "(" + "".join(ast.unparse(x) + ", " for x in c.args) + ")"
        out.append((cut(ast.unparse(c)), a, exp))
        if len(out) == NT:
            break
    return out


def same(a, b):
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b if isinstance(a, bool) and isinstance(b, bool) else False
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-9)
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return type(a) is type(b) and len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    return type(a) is type(b) and a == b


def run_tests(r, code, tests):
    """Per test: (line shown to the model, differs?)."""
    res = g["run_in_sandbox"](["-c", CALL_RUNNER, json.dumps([code, r["entry_point"], [a for _, a, _ in tests]])],
                              deadline_s=2.0, fuel=100_000_000, memory_bytes=256 * 1024 * 1024, output_bytes=512 * 1024)
    lines = []
    for l in (res.stdout or "").splitlines():
        try: lines.append(json.loads(l))
        except Exception: break
    out = []
    for i, (c, _, exp) in enumerate(tests):
        x = lines[0] if lines and "load" in lines[0] else lines[i] if i < len(lines) else None
        if x is None:
            out.append((f"{c} gives no result within the time and memory limits; expected {cut(repr(exp))}", True)); continue
        if "ok" not in x:
            out.append((f"{c} raises {cut(x.get('err') or x.get('load'))}; expected {cut(repr(exp))}", True)); continue
        try:
            d = not same(ast.literal_eval(x["ok"]), exp)
        except Exception:
            d = x["ok"] != repr(exp)
        out.append((f"{c} -> {cut(x['ok'])}; expected {cut(repr(exp))}" + (" (differs)" if d else " (matches)"), d))
    return out


if cmd == "tests":
    rows = [{"id": x["id"], "n": 1, "messages": [{"role": "user", "content": with_calls(BY[x["id"]]) + "\n\n"
             + T_TAIL.format(n=NT, entry=BY[x["id"]]["entry_point"])}]} for x in J(SRC / "q4_out.jsonl")]
    W(DST / "t_in.jsonl", rows); print(f"test prompts {len(rows)}")
else:
    TT = {x["id"]: parse_tests(x["texts"][0], BY[x["id"]]) for x in J(DST / "t_out.jsonl")}
    q5 = {x["id"]: x["texts"][0] for x in J(SRC / "q5_out.jsonl")}
    rows, prompts, ntest, nsamp = [], [], 0, 0
    for x in J(SRC / "q4_out.jsonl"):
        tid = x["id"]; r = BY[tid]; tests = TT.get(tid, []); ntest += bool(tests); texts = []
        for j, t in enumerate(x["texts"]):
            code = g["clean_code"](t, r)
            ok, fixed = has_program(q5[f"{tid}|{j}"], r) if f"{tid}|{j}" in q5 else (False, "")
            code = fixed if ok else code
            texts.append(fence(code) if code else t); nsamp += 1
            if not (code and tests and r["inputs"]):
                continue
            res = run_tests(r, code, tests)
            if any(d for _, d in res):
                results = call_results(r, code) + HINT.format(tests="\n".join(l for l, _ in res))
                prompts.append({"id": f"{tid}|{j}", "n": 1, "messages": [
                    {"role": "user", "content": q3_user(r)}, {"role": "assistant", "content": fence(code)},
                    {"role": "user", "content": FIX_USER.format(results=results)}]})
        rows.append(dict(x, texts=texts))
    W(DST / "q4_out.jsonl", rows); W(DST / "q5_in.jsonl", prompts); W(DST / "q5_out.jsonl", [])
    print(f"tasks with parsed tests {ntest}/{len(rows)}; candidates {nsamp}; repair prompts {len(prompts)}")
