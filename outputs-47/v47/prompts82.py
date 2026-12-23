"""The 631 step-2 prompts of the V80 notebook (its own code up to the sandbox cell), for a model that replaces Qwen3.5-9B. prompts82.py OUT.jsonl. Written with Claude."""
import json, os, re, sys, tempfile
R = os.path.abspath("../.."); out = os.path.abspath(sys.argv[1])
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=R + "/data", HW4_OUTPUT_DIR=tempfile.mkdtemp(prefix="hw4prompts_")); os.environ.pop("HW4_REUSE_DIR", None)
s = open("../v80nb/nb80_src.py").read(); g = {"__name__": "nb"}; s = s[: s.index("# %% [markdown]\n## 4. Sandbox")]
exec("\n".join(c for c in re.split(r"(?m)^(?=# %%)", s) if not c.startswith("# %% [markdown]")), g)
rows = [{"id": r["task_id"], "messages": g["chat_qwen"](r), "n": 4} for r in g["TASKS"]]
open(out, "w").write("".join(json.dumps(r) + "\n" for r in rows)); by = {r["id"]: r["messages"] for r in rows}
old = [json.loads(l) for l in open("../p65/in.jsonl")]; d = [x for x in old if x["id"].startswith("D|")]
diff = [x["id"] for x in d if by.get(x["id"].split("|")[-1]) != x["messages"]]
print(len(rows), "prompts; dev prompts of the pilot:", len(d), "differ:", diff); print(rows[40]["messages"][0]["content"][:900])
