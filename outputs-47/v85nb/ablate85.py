"""How many test answers change when one part of the V85 pipeline (prompts only, no output rules) is left out, after step 6 and before the final checks. There are no test labels, so
this measures influence, not correctness. Runs the notebook source with saved answers (CPU). Usage: ablate85.py ANSWERS_DIR. Adapted from v77nb/ablate77.py. Written with Claude."""
import json, os, re, shutil, sys, tempfile
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; tmp = tempfile.mkdtemp(prefix="abl85_", dir=os.environ.get("TMPDIR", "/tmp"))
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(O.parent / "data"), HW4_OUTPUT_DIR=tmp, HW4_REUSE_DIR=str(Path(sys.argv[1]).resolve()), HF_HUB_OFFLINE="1", CUDA_VISIBLE_DEVICES="")
g = {"__name__": "nb"}; rounds = []; slow = set(); CACHE = {}
for p in (H / "cache").glob("*.jsonl"):  # program runs stored by cache85.py
    for l in open(p):
        t, c, o, late = json.loads(l); CACHE[t, c] = o
        if late: slow.add((t, c))
print("cached program runs:", len(CACHE))
for c in re.split(r"(?m)^# %%", (H / "nb85_src.py").read_text())[1:]:
    if c.startswith(" [markdown]"): continue
    if "CHECKS = run_qwen(" in c: break
    if "def run_qwen(" in c:  # keep the programs of every repair round
        for a in ('QWEN3_CODES = repair_round("repair1"', 'UNCERTAIN = ['): assert c.count(a) == 1; c = c.replace(a, "ROUNDS.append(dict(QWEN3_CODES))\n" + a)
        g["ROUNDS"] = rounds
    exec(c, g)
    if "executed = {}" in c: g["executed"].update(CACHE)
    if "def collect_outputs(" in c:  # note the programs that only finish with the larger limits
        src = c[c.index("def collect_outputs("):c.index("def call_results(")].replace("return values", "(SLOW.add((row['task_id'], code)) if limits is LARGE_LIMITS else None)\n                return values")
        g["SLOW"] = slow; exec(src, g)
T, dev, key = g["TASKS"], g["DEV_IDS"], g["output_key"]
# answers to the original wording of every reworded task: V80's for the phrases that were rules until V80, V69's and V61's for the older fixes (one repair round where only one was made)
J = lambda p: [json.loads(l) for l in open(p)]; W = {r["task_id"]: r for r in T}; old = {}
def load(d, coder, first, fixed, q35, ids):
    files = {f: J(O / d / f) for f in (*coder, first, *fixed, q35)}
    for t in ids:
        t = "MBPP/" + t; row = W[t]; cc = lambda x: g["clean_code"](x, row)
        c = [cc(s) for f in coder for r in files[f] if r["task_id"] == t for s in r["samples"]]; f1 = [cc(s) for r in files[first] if r["id"] == t for s in r["texts"]]
        fx = {r["id"]: cc(r["texts"][0]) for f in fixed for r in files[f] if r["id"].split("|")[0] == t}
        old[t] = (c, [fx.get(f"{t}|{j}") or k for j, k in enumerate(f1)], f1, [cc(s) for r in files[q35] if r["id"] == t for s in r["texts"]])
load("v80nb/reuse", ("coder_2026.jsonl", "coder_2027.jsonl"), "qwen3_out.jsonl", ("repair1_out.jsonl", "repair2_out.jsonl"), "qwen35_out.jsonl", "106 143 651 709 951 490 906 374 26 104 534 391 857 411 387 243".split())
load("v69", ("s2_2026.jsonl", "s2_2027.jsonl"), "q4_out.jsonl", ("q5_out.jsonl",), "q35.jsonl", "652 218 899 838 907".split())
load("v61", ("s2_2026.jsonl", "s2_2027.jsonl"), "q4_out.jsonl", ("q5_out.jsonl",), "../v65/q4_out.jsonl", "128 241 452".split())
def answers(qwen3=None, coder=True, use3=True, use35="form", limits=True, agree=True, search=True, wording=True):
    out = {}
    for row in T:
        t = row["task_id"]; C, Q, F, X = (g["CODER_CODES"][t], (qwen3 or g["QWEN3_CODES"])[t], g["QWEN3_FIRST"][t], g["QWEN35_CODES"][t]) if wording or t not in old else old[t]
        c, q, x = C if coder else [], Q if use3 else [], X if use35 else []; codes = c + q + x; w = [1] * len(c) + [10] * (len(q) + len(x)); outs = g["run_codes"](row, codes); n = len(c) + len(q)
        if not limits: outs = [[] if (t, k) in slow else o for k, o in zip(codes, outs)]
        if use35 == "form":
            lead = g["vote"](outs[:n], w); form = [g["structure"](v) for v in outs[lead]] if lead is not None else [None]
            outs = [o if i < n or (None not in form and [g["structure"](v) for v in o] == form) else [] for i, o in enumerate(outs)]
        k = g["vote"](outs, w); out[t] = outs[k] if k is not None else []
        if agree and use3 and use35:
            found = {}
            for k in F + X:
                o = g["run_codes"](row, [k])[0]
                if o and not g["all_none"](o) and (limits or (t, k) not in slow): found.setdefault(key(o), []).append(o)
            best = max(found.values(), key=len, default=[])
            if len(best) >= 7: out[t] = best[0]
        if search and use3 and t in g["SEARCHED"]: out[t] = g["SEARCHED"][t][1]
    return out
full = answers(); wrong = [t for t in full if key(full[t]) != key(g["VOTED"][t][1])]; assert not wrong, wrong; print("\nprograms that need the larger limits:", len(slow))
for name, a in {"no Qwen3-8B": dict(use3=False), "no 7B": dict(coder=False), "no wording fixes": dict(wording=False), "no Qwen3.5-9B": dict(use35=None), "no self-repair": dict(qwen3=rounds[0]),
                "one repair round": dict(qwen3=rounds[1]), "no larger limits": dict(limits=False), "no agreement rule": dict(agree=False), "no search step": dict(search=False),
                "Qwen3.5-9B votes on every task": dict(use35="all")}.items():
    r = answers(**a); d = [t for t in full if key(r[t]) != key(full[t])]; test = [t.split("/")[1] for t in d if t not in dev]; print(f"{name:32s} test {len(test):3d}, dev {len(d) - len(test)}: {' '.join(test[:60])}")
shutil.rmtree(tmp)
