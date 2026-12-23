"""How many test answers change when one part of the V87 pipeline is left out, after the search step and before the final checks. There are no test labels, so this measures influence, not
correctness. Runs the notebook source with saved answers (CPU). Usage: ablate87.py ANSWERS_DIR [SRC.py]. Adapted from v85nb/ablate85.py. Written with Claude."""
import json, os, re, shutil, sys, tempfile
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; SRC = sys.argv[2] if len(sys.argv) > 2 else "nb87_plain_src.py"; tmp = tempfile.mkdtemp(prefix="abl87_", dir=os.environ.get("TMPDIR", "/tmp"))
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(O.parent / "data"), HW4_OUTPUT_DIR=tmp, HW4_REUSE_DIR=str(Path(sys.argv[1]).resolve()), HF_HUB_OFFLINE="1", CUDA_VISIBLE_DEVICES="")
g = {"__name__": "nb"}; rounds = []; slow = set(); CACHE = {}
for p in (O / "v85nb/cache").glob("*.jsonl"):  # program runs stored by cache85.py
    for l in open(p):
        t, c, o, late = json.loads(l); CACHE[t, c] = o
        if late: slow.add((t, c))
print("cached program runs:", len(CACHE))
for c in re.split(r"(?m)^# %%", (H / SRC).read_text())[1:]:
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
def answers(qwen3=None, coder=True, use3=True, use35="form", limits=True, agree=True, search=True):
    out = {}
    for row in T:
        t = row["task_id"]; C, Q, F, X = (g["CODER_CODES"][t], (qwen3 or g["QWEN3_CODES"])[t], g["QWEN3_FIRST"][t], g["QWEN35_CODES"][t])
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
for name, a in {"no Qwen3-8B": dict(use3=False), "no 7B": dict(coder=False), "no Qwen3.5-9B": dict(use35=None), "no self-repair": dict(qwen3=rounds[0]),
                "one repair round": dict(qwen3=rounds[1]), "no larger limits": dict(limits=False), "no agreement rule": dict(agree=False), "no search step": dict(search=False),
                "Qwen3.5-9B votes on every task": dict(use35="all")}.items():
    r = answers(**a); d = [t for t in full if key(r[t]) != key(full[t])]; test = [t.split("/")[1] for t in d if t not in dev]; print(f"{name:32s} test {len(test):3d}, dev {len(d) - len(test)}: {' '.join(test[:60])}")
shutil.rmtree(tmp)
