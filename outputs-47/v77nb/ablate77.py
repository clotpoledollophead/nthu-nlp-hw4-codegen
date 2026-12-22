"""How many test answers change when one part of the V77 pipeline is left out (vote only, before the final checks). There are no test
labels, so this measures influence, not correctness. Runs the notebook source with the saved answers. Written with Claude."""
import json, os, re, sys
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(O.parent / "data"), HW4_OUTPUT_DIR=str(H / "run_ablate"), HW4_REUSE_DIR=str(H / "reuse"), CUDA_VISIBLE_DEVICES="")
g = {"__name__": "nb"}; rounds = []; slow = set()
for c in re.split(r"(?m)^# %%", (H / "nb77_src.py").read_text())[1:]:
    if c.startswith(" [markdown]"): continue
    if "CHECKS = run_qwen(" in c: break
    if "def run_qwen(" in c:  # keep the programs of every repair round
        for a in ('QWEN3_CODES = repair_round("repair1"', 'UNCERTAIN = ['): assert c.count(a) == 1; c = c.replace(a, "ROUNDS.append(dict(QWEN3_CODES))\n" + a)
        g["ROUNDS"] = rounds
    exec(c, g)
    if "def collect_outputs(" in c:  # note the programs that only finish with the larger limits
        both, normal, large = g["collect_outputs"], g["LIMITS"], g["LARGE_LIMITS"]
        src = c[c.index("def collect_outputs("):c.index("def call_results(")].replace("return values", "(SLOW.add((row['task_id'], code)) if limits is LARGE_LIMITS else None)\n                return values")
        g["SLOW"] = slow; exec(src, g)
T, dev = g["TASKS"], g["DEV_IDS"]
def answers(qwen3=None, coder=True, use3=True, use35="form", rules=True, tidy=True, limits=True):
    out = {}
    for row in T:
        t = row["task_id"]; c, q, x = g["CODER_CODES"][t] if coder else [], (qwen3 or g["QWEN3_CODES"])[t] if use3 else [], g["QWEN35_CODES"][t] if use35 else []
        codes = c + q + x; w = [1] * len(c) + [10] * (len(q) + len(x)); outs = g["run_codes"](row, codes)
        if not limits: outs = [[] if (t, k) in slow else o for k, o in zip(codes, outs)]
        if tidy: outs = [g["tidy"](row, o) for o in outs]
        bad = [rules and bool(g["broken_rules"](row, o)) for o in outs]; n = len(c) + len(q)
        if use35 == "form":
            lead = g["vote"](g["drop_broken"](outs[:n], bad[:n]), w); form = [g["structure"](v) for v in outs[lead]] if lead is not None else [None]
            for i in range(n, len(codes)):
                if None in form or bad[i] or [g["structure"](v) for v in outs[i]] != form: outs[i], bad[i] = [], False
        outs = g["drop_broken"](outs, bad); k = g["vote"](outs, w); out[t] = outs[k] if k is not None else []
    return out
full = answers(); assert all(full[t] == g["VOTED"][t][1] for t in full); print("\nslow programs used:", len(slow))
for name, a in {"no output rules": dict(rules=False), "no rules and no rewrites": dict(rules=False, tidy=False), "no larger limits": dict(limits=False),
                "no self-repair": dict(qwen3=rounds[0]), "one repair round": dict(qwen3=rounds[1]), "no Qwen3.5-9B": dict(use35=None),
                "Qwen3.5-9B votes on every task": dict(use35="all"), "no 7B": dict(coder=False), "no Qwen3-8B": dict(use3=False)}.items():
    r = answers(**a); d = [t for t in full if r[t] != full[t]]; test = [t.split("/")[1] for t in d if t not in dev]
    print(f"{name:32s} test {len(test):3d}, dev {len(d) - len(test)}: {' '.join(test[:60])}")
