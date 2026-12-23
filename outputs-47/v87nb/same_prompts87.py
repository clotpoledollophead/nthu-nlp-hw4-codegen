"""Were the saved answers to the original wording of the 24 tasks made with exactly the prompts that V87 builds? Compares V80's prompt functions (16 tasks) and the saved input files of V69 / V61 / V65 (8 tasks).
CPU only. Written with Claude."""
import sys; sys.path.insert(0, "../e213"); from common213 import *
E = Path(__file__).resolve().parent
def load(src):
    n = {"__name__": "nb"}; os.environ.pop("HW4_REUSE_DIR", None)
    for c in re.split(r"(?m)^# %%", src.read_text())[1:]:
        if c.startswith(" [markdown]"): continue
        if "def sample_coder(" in c: break
        exec(c, n)
    return n
n87 = load(E / "nb87_src.py"); R87 = {r["task_id"]: r for r in n87["TASKS"]}; n80 = load(O / "v80nb/nb80_src.py"); R80 = {r["task_id"]: r for r in n80["TASKS"]}
A = ["MBPP/" + t for t in "106 143 651 709 951 490 906 374 26 104 534 391 857 411 387 243".split()]; q = n80.get("chat_qwen") or n80["chat_qwen3"]
print("V80 (16 tasks): 7B prompts equal", sum(n80["chat_coder"](R80[t]) == n87["chat_coder"](R87[t]) for t in A), "| thinking prompts equal", sum(q(R80[t]) == n87["chat_qwen"](R87[t]) for t in A), "| descriptions equal", sum(R80[t]["prompt"] == R87[t]["prompt"] for t in A), [t for t in A if R80[t]["prompt"] != R87[t]["prompt"]])
print("sampling the same:", n80["SAMPLING"] == n87["SAMPLING"], n87["SAMPLING"])
for name, ids in (("v69/q4_in.jsonl", "652 218 899 838 907"), ("v69/q35_in.jsonl", "652 218 899 838 907"), ("v61/q4_in.jsonl", "128 241 452"), ("v65/q4_in.jsonl", "128 241 452")):
    p = O / name
    if not p.exists(): print(name, "not saved"); continue
    D = {r["id"]: r["messages"] for r in map(json.loads, open(p))}; print(name, {t: D.get("MBPP/" + t) == n87["chat_qwen"](R87["MBPP/" + t]) if "MBPP/" + t in D else "no entry" for t in ids.split()})
