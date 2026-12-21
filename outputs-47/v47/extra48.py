"""V49 / V50 helpers on top of V48's files (all ids/prompts as in vote47.py).
  cut4  SRC DST   : step-4 samples that hit the 6144-token reasoning budget -> DST/q4_cut_in.jsonl (one prompt per task,
                    n = number of cut samples) for q47.py --think 12288
  merge4 SRC DST  : DST/q4_out.jsonl = SRC's step 4 with the cut samples replaced by DST/q4_cut_out.jsonl (in order);
                    DST/q5_redo_in.jsonl = step-5 prompts for the replaced samples only
  merge5 SRC DST  : DST/q5_out.jsonl = SRC's step 5 minus the replaced ids + DST/q5_redo_out.jsonl
  redo7 SRC DST   : after vote47 vote --dir DST: tasks whose voted program changed -> DST/q7_redo.jsonl; the other tasks'
                    step-7 outputs are copied from SRC into DST/q7_out.jsonl (q7_redo_out is appended later)
  pred  DST       : V50 prediction prompts (V41's prompt; Qwen3 thinking) for the routed tasks -> DST/pred_in.jsonl
Usage: python extra48.py CMD [SRC] DST"""
# Generative AI usage: written with help from Claude (Anthropic).
import ast, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common47 import g, TASKS, chat_fix

BY_ID = {r["task_id"]: r for r in TASKS}
cmd, *dirs = sys.argv[1:]
DST = Path(dirs[-1]); SRC = Path(dirs[0]) if len(dirs) > 1 else None
DST.mkdir(exist_ok=True)
J = lambda p: [json.loads(l) for l in open(p)]
W = lambda p, xs: open(p, "w").write("".join(json.dumps(x) + "\n" for x in xs))
from common47 import chat_q3

if cmd == "cut4":
    out = [{"id": x["id"], "messages": chat_q3(BY_ID[x["id"]]), "n": sum(x["cut"])} for x in J(SRC / "q4_out.jsonl")
           if any(x["cut"])]
    W(DST / "q4_cut_in.jsonl", out); print(f"cut samples {sum(x['n'] for x in out)} in {len(out)} tasks")

elif cmd == "merge4":
    new = {x["id"]: list(x["texts"]) for x in J(DST / "q4_cut_out.jsonl")}
    rows, redo = [], []
    for x in J(SRC / "q4_out.jsonl"):
        x = dict(x, texts=list(x["texts"])); r = BY_ID[x["id"]]
        for j, c in enumerate(x["cut"]):
            if c and new.get(x["id"]):
                x["texts"][j] = new[x["id"]].pop(0)
                code = g["clean_code"](x["texts"][j], r)
                if code and r["inputs"]:
                    redo.append({"id": f"{x['id']}|{j}", "messages": chat_fix(r, code), "n": 1})
        rows.append(x)
    W(DST / "q4_out.jsonl", rows); W(DST / "q5_redo_in.jsonl", redo); print(f"replaced; step-5 redo prompts {len(redo)}")

elif cmd == "merge5":
    redo = {x["id"] for x in J(DST / "q5_redo_in.jsonl")}
    keep = [x for x in J(SRC / "q5_out.jsonl") if x["id"] not in redo] + J(DST / "q5_redo_out.jsonl")
    W(DST / "q5_out.jsonl", keep); print(f"step 5 merged: {len(keep)}")

elif cmd == "redo7":
    a = {x["task_id"]: x["code"] for x in J(SRC / "voted.jsonl")}
    b = {x["task_id"]: x["code"] for x in J(DST / "voted.jsonl")}
    ch = {k for k in a if a[k] != b[k]}
    W(DST / "q7_out.jsonl", [x for x in J(SRC / "q7_out.jsonl") if x["id"].split("|")[0] not in ch])
    W(DST / "q7_redo.jsonl", [x for x in J(DST / "q7_in.jsonl") if x["id"].split("|")[0] in ch])
    print(f"voted program changed in {len(ch)} tasks: {' '.join(sorted(ch))}")

elif cmd == "pred":
    PROMPT = ("You work out exactly what a Python function described in words returns. For each call, reason about the "
              "exact return value (type, order, formatting). Then answer with one line per call, in the given order, "
              "exactly in the form: assert CALL == VALUE   where VALUE is a Python literal. Write nothing else after "
              "the assert lines.")  # = gen31.PRED_PROMPT (V41)
    out = []
    for tid in (Path(SRC or DST) / "routed.txt").read_text().split():
        r = BY_ID[tid]
        if not r["inputs"]:
            continue
        cl = []
        for s in r["inputs"]:  # every call (parse_pred needs one line per input)
            try:
                t = ast.parse(s, mode="eval").body
                a = ", ".join(ast.unparse(e) for e in t.elts) if isinstance(t, ast.Tuple) else ast.unparse(t)
            except SyntaxError:
                a = s
            cl.append(f"{r['entry_point']}({a})")
        desc = r["prompt"].split("\n\nImplement")[0]
        out.append({"id": tid, "messages": [{"role": "system", "content": PROMPT},
                                            {"role": "user", "content": desc + "\n\nCalls:\n" + "\n".join(cl)}], "n": 1})
    W(DST / "pred_in.jsonl", out); print(f"pred prompts {len(out)}")
