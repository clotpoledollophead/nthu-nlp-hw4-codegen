"""E466, step 1: the program behind version 101's answer for every test task (short and exact descriptions), as in E337: the most frequent form among Coder-7B's plain completions that return this answer, otherwise among all programs that do.
Adds one cell to the notebook source and runs it with the saved answers (v89nb/collect89.py). -> raw466.json {task id: [description, program, from a plain completion, share of the plain completions that return the answer, short description]}. No reference answers.
Usage: pool466.py. Generative AI usage: written with help from Claude."""
import os, subprocess, sys
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; src = O / "v101nb/nb101_src.py"; out = O / "v89nb/cache/nb101_src_pool466.py"
out.write_text(src.read_text().rstrip("\n") + f'''

# %%
POOL = {{}}
for row in TEST:
    tid = row["task_id"]
    if ANSWERS[tid]:
        key, programs = answer_key(ANSWERS[tid]), rivals(row)[1]; codes = programs.get(key, []); plain_all = set(PLAIN_CODES[tid])
        plain = [code for code in codes if code in plain_all]; typical = typical_programs(plain, 1) or typical_programs(codes, 1); share = shares(run_codes(row, PLAIN_CODES[tid])).get(key, 0)
        if typical:
            POOL[tid] = [description(row), typical[0], bool(plain), share, tid in OWN_WORDING]
Path({str(H / "raw466.json")!r}).write_text(json.dumps(POOL))
''')
subprocess.run([sys.executable, "-W", "ignore", "collect89.py", "test"], cwd=O / "v89nb", check=True, env=dict(os.environ, TAG="_p466", SRC="cache/nb101_src_pool466.py", OPENBLAS_NUM_THREADS="1"), stdout=open(H / "pool466.log", "w"), stderr=subprocess.STDOUT)
