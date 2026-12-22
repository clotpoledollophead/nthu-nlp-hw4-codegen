"""Equivalence check: notebook code (nb77_src.py) vs the scripts and prompts of the V77 leaderboard run. Written with Claude.
Runs the whole notebook with the saved answers (no GPU) and compares prompts, rewrites, rule decisions, votes and the CSV."""
import json, os, re, sys, time
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; J = lambda p: [json.loads(l) for l in open(p)]
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(O.parent / "data"), HW4_OUTPUT_DIR=str(H / "run_check"), HW4_REUSE_DIR=str(H / "reuse"),
                  CUDA_VISIBLE_DEVICES="", HW4_CLARIFY="74", HW4_SLOW="1")
sys.path[:0] = [str(O / "v47"), str(O)]
import common47 as C, spec_check as sc, rules45 as r45, rules58 as r58
sc.PLURAL_OK = True; r58.SET_ORDER = True; ALL = ("main", "b", "c", "d", "e", "f", "g", "h", "i")
new = lambda v: [O / f"v{v}/new/q4_in.jsonl"]; fix = lambda v: [O / f"v{v}/new/q5_in.jsonl"]
ORIG = {"qwen3": [O / "v47/q4_in.jsonl", O / "v69/q4_new_in.jsonl"] + new(71) + new(72) + new(74),
        "repair1": [O / "v47/q5_in.jsonl", O / "v69/q5_new_in.jsonl"] + fix(71) + fix(72) + fix(74), "repair2": [O / "v52/q5_in.jsonl"],
        "qwen35": [O / "v65/q4_in.jsonl", O / "v69/q35_new_in.jsonl"] + new(71) + new(72) + new(74), "check": [O / "v77v/q7_in.jsonl"]}
def wrap(f):
    def h(name, model, prompts, extra_context, required=True):
        want = {}
        for p in ORIG[name]:
            for x in J(p): want[x["id"]] = (x["messages"], x["n"])
        got = {i: (m, n) for i, m, n in prompts}; bad = [i for i in got if i in want and want[i] != got[i]]; no = [i for i in got if i not in want]
        print(f"   CHECK {name}: {len(got)} prompts, {len(bad)} differ from the original run {bad[:8]}, {len(no)} not in it {sorted({i.split('|')[0] for i in no})[:9]}", flush=True)
        for i in bad[:2]:
            a, b = want[i][0][-1]["content"], got[i][0][-1]["content"]; print("      original:", repr(a[180:480])); print("      notebook:", repr(b[180:480]))
        return f(name, model, prompts, extra_context, required)
    return h
g = {"__name__": "nb"}; t = time.time()
for c in re.split(r"(?m)^# %%", (H / "nb77_src.py").read_text())[1:]:
    if c.startswith(" [markdown]"): continue
    if "def run_qwen(" in c:
        a, b = c.split("\nQWEN3_CODES = first_answers(", 1); exec(a, g); g["run_qwen"] = wrap(g["run_qwen"]); exec("QWEN3_CODES = first_answers(" + b, g)
        (H / "uncertain.txt").write_text("\n".join(r["task_id"] for r in g["UNCERTAIN"]) + "\n")
    else: exec(c, g)
    if "def clarify(" in c:
        T = {r["task_id"]: r for r in C.TASKS}
        print("prompts reworded differently:", [r["task_id"] for r in g["TASKS"] if r["prompt"] != T[r["task_id"]]["prompt"]],
              "| 7B prompts different:", sum(C.chat_7b(T[r["task_id"]]) != g["chat_coder"](r) for r in g["TASKS"]))
    print(f"   [{time.time() - t:.0f}s]", flush=True)
V = {x["task_id"]: x for x in J(O / "v77v/voted.jsonl")}
print("votes with other answers:", [i for i in V if V[i]["outs"] != g["VOTED"][i][1]], "| other winning program:", [i for i in V if V[i]["code"] != g["VOTED"][i][0]])
n = nb = d = e = 0; row = {r["task_id"]: r for r in g["TASKS"]}
for (tid, code), o in g["executed"].items():
    if not o: continue
    r = row[tid]; desc = g["description"](r); a, b = r58.normalize(desc, o), g["tidy"](r, o); e += a != b
    old = bool(r58.violations(desc, r["inputs"], a, ALL) or r45.violations(desc, r["inputs"], a) or (tid not in g["DEV_IDS"] and sc.violations(desc, r["inputs"], a)))
    now = bool(g["broken_rules"](r, b)); n += 1; nb += old; d += old != now
    if old != now: print("rule diff", tid, old, now, g["broken_rules"](r, b), json.dumps(b)[:120])
print(f"rules: {n} programs with outputs, {nb} break one, {d} decisions different; rewrites different: {e}")
print("CSV identical to submission-v77.csv:", (H / "run/submission.csv").read_bytes() == (O / "submission-v77.csv").read_bytes(), f"[{time.time() - t:.0f}s]")
