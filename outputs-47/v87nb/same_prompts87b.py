"""The other 8 tasks: which saved input files contain them, and are those prompts the ones V87 builds? Written with Claude."""
import sys; sys.path.insert(0, "../e213"); from common213 import *
import glob
n87 = {"__name__": "nb"}
for c in re.split(r"(?m)^# %%", (Path(__file__).resolve().parent / "nb87_src.py").read_text())[1:]:
    if c.startswith(" [markdown]"): continue
    if "def sample_coder(" in c: break
    exec(c, n87)
R = {r["task_id"]: r for r in n87["TASKS"]}; ids = ["MBPP/" + t for t in "652 218 899 838 907 128 241 452".split()]
for p in sorted(glob.glob(str(O / "v[4-7]*/*in*.jsonl"))):
    hit = {}
    for l in open(p):
        r = json.loads(l); t = r["id"].split("|")[0]
        if t in ids and "messages" in r and "|" not in r["id"]: hit[t[5:]] = r["messages"] == n87["chat_qwen"](R[t])
    if hit: print(p.split("outputs-47/")[1], hit)
def has(p, t):
    if not (O / p).exists(): return "-"
    return next((len(r.get("samples") or r["texts"]) for r in map(json.loads, open(O / p)) if (r.get("task_id") or r["id"]) == t), 0)
for t in ids: print(t, {p: has(p, t) for p in ("v61/s2_2026.jsonl", "v61/q4_out.jsonl", "v65/q4_out.jsonl", "v69/s2_2026.jsonl", "v69/q4_out.jsonl", "v69/q35.jsonl", "v69/q4_new_out.jsonl", "v69/q35_new_out.jsonl")})
