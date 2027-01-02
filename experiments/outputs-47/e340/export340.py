"""E340, step 1: all programs of every task, grouped by their result, with the text in front of them (header of the task; the eight similar solved tasks of step 8), for reading the internal states of Coder-7B. Adds one cell to version 92's source and runs it with the
saved answers (v89nb/collect89.py, own TAG). The exact test descriptions also get the header and the solved tasks for their short sentence (E308, data/test.jsonl). -> programs_MODE.json. Usage: export340.py MODE. Written with Claude."""
import json, os, subprocess, sys
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; MODE = sys.argv[1]; out = O / f"v89nb/cache/nb92_src_probe_{MODE}.py"
out.write_text((O / "v92nb/nb92_src.py").read_text().rstrip("\n") + f'''

# %%
SHORT_ROWS = {{row["task_id"]: row for row in read_jsonl({str(O / "e308/data/test.jsonl")!r})}} if {MODE!r} == "test" else {{}}
PROBE = {{}}
for row in TEST:
    tid, results = row["task_id"], {{}}
    named = [("c7", CODER_CODES[tid]), ("q3", QWEN3_CODES[tid]), ("q3first", QWEN3_FIRST[tid]), ("q35", QWEN35_CODES[tid]), ("p7", PLAIN_CODES[tid])]
    named += [("p" + name[4:], codes[tid]) for name, codes in OTHER_PLAIN.items() if tid in codes]
    for name, codes in named:
        for code, outputs in zip(codes, run_codes(row, codes)):
            if outputs and not all_none(outputs):
                try:
                    form = bare_code(code)
                except (SyntaxError, ValueError, RecursionError):
                    continue
                forms = results.setdefault(answer_key(outputs), {{}}).setdefault(name, {{}})
                forms[form] = forms.get(form, 0) + 1
    PROBE[tid] = {{"own": tid in OWN_WORDING, "old": answer_key(FINAL[tid][1]) if FINAL[tid][1] else None, "final": answer_key(ANSWERS[tid]) if ANSWERS[tid] else None, "text": description(row), "header": file_header(row),
                  "prefix": plain_prompt(row), "results": results}}
    if tid in SHORT_ROWS:
        short = dict(row, prompt=SHORT_ROWS[tid]["prompt"])
        PROBE[tid]["short"] = {{"text": description(short), "header": file_header(short), "prefix": plain_prompt(short)}}
Path({str(H / f"programs_{MODE}.json")!r}).write_text(json.dumps(PROBE))
print("probe:", len(PROBE), "tasks,", sum(len(p["results"]) > 1 for p in PROBE.values()), "with different results,", sum(len(f) for p in PROBE.values() for r in p["results"].values() for f in r.values()), "forms")
''')
subprocess.run([sys.executable, "-W", "ignore", "collect89.py", MODE, "strict"], cwd=O / "v89nb", check=True, env=dict(os.environ, TAG="_p40", SRC=str(out.relative_to(O / "v89nb")), OPENBLAS_NUM_THREADS="1", CUDA_VISIBLE_DEVICES=""), stdout=open(H / f"export_{MODE}.log", "w"), stderr=subprocess.STDOUT)
