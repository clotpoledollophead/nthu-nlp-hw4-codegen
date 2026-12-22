"""V69 = V61 + Qwen3.5 votes on number / true-false answers + rules69 + clarified prompts (clarify69), without the 1.5B and
without routing: every task is asked (3 models: 7B, Qwen3-8B, Qwen3.5-9B).
V61's saved generations are reused wherever the prompt and the routing are unchanged. Run with HW4_CLARIFY=1. Stages:
  ids    : tasks whose prompt changed -> clar_ids.txt (7B samples them again, two seeds)
  route  : 7B samples = V61's + the new ones; q4_new_in.jsonl = tasks without a usable step-4 answer (the same prompts go to Qwen3.5: q35_new_in.jsonl)
  prep5  : merged step 4 -> q4_out.jsonl, q35.jsonl; step-5 prompts of the new samples -> q5_new_in.jsonl
  merge5 : q5_out.jsonl
  redo7  : step-7 checks for tasks whose voted program differs from V61's, or whose prompt changed
Usage: HW4_CLARIFY=1 python build69.py STAGE"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, os, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import common47 as C
assert os.environ.get("HW4_CLARIFY")
g, D, A = C.g, Path(os.environ.get("V69_DIR", "../v69")), Path("../v61"); D.mkdir(exist_ok=True)
J = lambda p: [json.loads(l) for l in open(p)]
W = lambda p, xs: open(p, "w").write("".join(json.dumps(x) + "\n" for x in xs))
BY = {r["task_id"]: r for r in C.TASKS}; NEW = [t for t, r in BY.items() if r["clarified"]]
cmd = sys.argv[1]
if cmd == "ids":
    (D / "clar_ids.txt").write_text("\n".join(NEW) + "\n"); print("prompt changed:", *NEW)
elif cmd == "route":
    S = {t: [] for t in BY}
    for s in ("2026", "2027"):
        new = J(D / f"s2_{s}_new.jsonl"); assert {x["task_id"] for x in new} == set(NEW)
        rows = [x for x in J(A / f"s2_{s}.jsonl") if x["task_id"] not in NEW] + new
        W(D / f"s2_{s}.jsonl", rows)
        for x in rows: S[x["task_id"]] += x["samples"]
    W(D / "s1.jsonl", [{"task_id": t, "samples": []} for t in BY])  # the 1.5B is not used
    for t in NEW:
        _, outs = g["run_candidates"](BY[t], S[t])
        c = Counter(json.dumps(o, sort_keys=True) for o in outs if o and not all(v is None for v in o)); print(t, "7B again:", c.most_common(3))
    routed = list(BY); (D / "routed.txt").write_text("\n".join(routed) + "\n")  # no routing: every task goes to both Qwen models
    have = lambda p: {x["id"] for x in J(p)} - set(NEW)
    for src, out in ((A / "q4_out.jsonl", "q4_new_in.jsonl"), (Path("../v65/q4_out.jsonl"), "q35_new_in.jsonl")):
        need = [t for t in routed if t not in have(src)]
        W(D / out, [{"id": t, "messages": C.chat_q3(BY[t]), "n": 4} for t in need]); print(out, len(need), "tasks", *need[:60])
    print(f"routed {len(routed)} of {len(BY)}")
elif cmd in ("prep5", "merge35"):
    routed = set((D / "routed.txt").read_text().split())
    src, new, out = ((A / "q4_out.jsonl", "q4_new_out.jsonl", "q4_out.jsonl") if cmd == "prep5" else
                     (Path("../v65/q4_out.jsonl"), "q35_new_out.jsonl", "q35.jsonl"))
    n = J(D / new); ids = {x["id"] for x in n}
    rows = [x for x in J(src) if x["id"] in routed and x["id"] not in ids and x["id"] not in NEW] + n
    assert {x["id"] for x in rows} == routed, (out, routed - {x["id"] for x in rows}); W(D / out, rows); print(out, len(rows), "tasks")
    if cmd == "merge35": sys.exit()
    q = []
    for x in J(D / "q4_new_out.jsonl"):
        r = BY[x["id"]]
        for j, t in enumerate(x["texts"]):
            c = g["clean_code"](t, r)
            if c and r["inputs"]: q.append({"id": f"{x['id']}|{j}", "messages": C.chat_fix(r, c), "n": 1})
    W(D / "q5_new_in.jsonl", q); print("step-5 prompts", len(q))
elif cmd == "merge5":
    routed = set((D / "routed.txt").read_text().split()); new = J(D / "q5_new_out.jsonl"); fresh = {x["id"] for x in J(D / "q4_new_out.jsonl")}
    assert len(new) == len(J(D / "q5_new_in.jsonl"))
    T = lambda i: i.split("|")[0]
    W(D / "q5_out.jsonl", [x for x in J(A / "q5_out.jsonl") if T(x["id"]) in routed and T(x["id"]) not in fresh] + new)
elif cmd == "redo7":
    a, b = ({x["task_id"]: x["code"] for x in J(p / "voted.jsonl")} for p in (A, D))
    ch = {t for t in b if a[t] != b[t]} | set(NEW); T = lambda i: i.split("|")[0]
    W(D / "q7_out.jsonl", [x for x in J(A / "q7_out.jsonl") if T(x["id"]) not in ch])
    W(D / "q7_redo.jsonl", [x for x in J(D / "q7_in.jsonl") if T(x["id"]) in ch]); print(f"checks again for {len(ch)}:", *sorted(ch))
