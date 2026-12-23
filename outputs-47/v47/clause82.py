"""Idea Z: 'every phrase matters' prompt for Qwen3.5-9B on reworded descriptions (134 labelled tasks in test style + the reworded test tasks).
clause82.py prep OUT.jsonl | clause82.py eval IN.jsonl OUT.json (outputs per sample). Written with Claude."""
import json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import style79 as S
O = Path(__file__).resolve().parents[1]; R = O.parent
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(R / "data"), HW4_OUTPUT_DIR=str(O / "v80/tmp"), HF_HUB_OFFLINE="1"); os.environ.pop("HW4_REUSE_DIR", None)
g = {"__name__": "nb"}
for c in re.split(r"(?m)^# %%", (O / "v77nb/nb77_src.py").read_text())[1:]:
    if c.startswith(" [markdown]"): continue
    if "def sample_coder(" in c: break
    exec(c, g)
ASK = ("First go through the description phrase by phrase. For each phrase, say what it tells you about the values that the calls above should "
       "return. The author added every phrase for a reason. If your first reading makes a phrase unnecessary, or describes a case that could never "
       "happen, that reading is probably wrong: find the reading in which every phrase matters.\n\nThen write the complete Python function `{entry}`. "
       "Follow every detail of the description exactly (return value and type, ordering, bounds, edge cases). Give the final code in one ```python "
       "block with the imports it needs and no tests or examples.")
rows = {r["task_id"]: r for r in g["TRAIN"] + g["DEV"] + g["TASKS"]}
if sys.argv[1] == "prep":
    out = []
    for l in open(O / "val63/q4_in.jsonl"):
        x = json.loads(l); t = x["id"]; old = g["QWEN3_TASK"].format(entry=rows[t]["entry_point"]); m = x["messages"]
        assert len(m) == 1 and m[0]["content"].count(old) == 1, t
        out.append({"id": t, "messages": [{"role": "user", "content": m[0]["content"].replace(old, ASK.format(entry=rows[t]["entry_point"]))}], "n": 2})
    n = len(out)
    for r in g["TASKS"]:
        t = r["task_id"]
        if t in S.test and S.original(S.D(S.test[t])) <= 0 and r.get("inputs"):
            out.append({"id": t, "messages": [{"role": "user", "content": g["with_calls"](r) + "\n\n" + ASK.format(entry=r["entry_point"])}], "n": 2})
    open(sys.argv[2], "w").write("".join(json.dumps(x) + "\n" for x in out)); print(n, "labelled +", len(out) - n, "test prompts"); print(out[0]["messages"][0]["content"]); print(len({x["id"] for x in out}))
if sys.argv[1] == "eval":
    A = [json.loads(l) for f in sys.argv[2].split(",") for l in open(f)]
    def one(j):
        t, s = j; r = rows[t]; c = g["clean_code"](s, r); o = g["collect_outputs"](r, c) if c else None
        return g["output_key"](o) if o else ""
    J = [(x["id"], s) for x in A for s in x["texts"]]
    with ThreadPoolExecutor(12) as ex: K = list(ex.map(one, J))
    res = {}
    for (t, _), k in zip(J, K): res.setdefault(t, []).append(k)
    json.dump(res, open(sys.argv[3], "w")); print(len(res), "tasks,", sum(not k for k in K), "of", len(K), "samples failed")
