"""E337, step 1: for every exact test description the program behind version 92's answer that looks most like the collection: the most frequent form among Coder-7B's plain completions that return this answer, otherwise among all programs that do.
Adds one cell to the notebook source and runs it with the saved answers (v89nb/collect89.py). -> pool337.json: {task id: [short sentence of E308 if it was really shortened, else the exact description; program]}. Usage: pool337.py. Written with Claude."""
import json, os, subprocess, sys
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; src = O / "v92nb/nb92_src.py"; out = O / "v89nb/cache/nb92_src_pool.py"
out.write_text(src.read_text().rstrip("\n") + f'''

# %%
POOL = {{}}
for row in EXACT_ROWS:
    if ANSWERS[row["task_id"]]:
        codes = rivals(row)[1].get(answer_key(ANSWERS[row["task_id"]]), [])
        plain = [code for code in codes if code in set(PLAIN_CODES[row["task_id"]])]
        typical = typical_programs(plain, 1) or typical_programs(codes, 1)
        if typical:
            POOL[row["task_id"]] = [description(row), typical[0], bool(plain)]
Path({str(H / "raw337.json")!r}).write_text(json.dumps(POOL))
''')
subprocess.run([sys.executable, "-W", "ignore", "collect89.py", "test", "strict"], cwd=O / "v89nb", check=True, env=dict(os.environ, TAG="_p37", SRC="cache/nb92_src_pool.py", OPENBLAS_NUM_THREADS="1"), stdout=open(H / "pool337.log", "w"))
S, K, R = json.load(open(O / "e308/short308.json")), set(json.load(open(O / "e308/kept308.json"))), json.load(open(H / "raw337.json")); P = {t: [S[t] if t in K else d, c] for t, (d, c, _) in R.items()}
(H / "pool337.json").write_text(json.dumps(P)); print(len(P), "exact tasks with a program;", sum(t in K for t in P), "with a short sentence;", sum(x[2] for x in R.values()), "programs are plain completions")
