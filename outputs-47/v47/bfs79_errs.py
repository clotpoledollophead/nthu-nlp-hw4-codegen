"""Why did search programs fail? Prints length, the error of the first input and the code. bfs79_errs.py FILE TASK. Written with Claude."""
import ast, json, subprocess, sys
f, t = sys.argv[1], sys.argv[2]
rows = {json.loads(l)["task_id"]: json.loads(l) for l in open("../../data/test.jsonl", encoding="utf-8-sig") if l.strip()}
import re
for x in map(json.loads, open(f)):
    if x["task_id"] != t: continue
    for i, (s, o) in enumerate(zip(x["samples"], x["outputs"])):
        m = re.search(r"```(?:python)?\n(.*?)(```|\Z)", s, re.S); code = m.group(1) if m else s; name = rows[t]["entry_point"]
        try: r = subprocess.run([sys.executable, "-I", "-c", code + f"\nprint({name}(*{rows[t]['inputs'][0]}))"], capture_output=True, text=True, timeout=5); e = (r.stdout.strip() or r.stderr.strip().split("\n")[-1])[:160]
        except subprocess.TimeoutExpired: e = "timeout 5 s"
        print(f"--- {i}: {len(s)} characters, closed block {s.count('```') >= 2}, saved output {o[:40] or 'error'} | first input: {e}")
        if len(sys.argv) > 3: print(code[:1500])
