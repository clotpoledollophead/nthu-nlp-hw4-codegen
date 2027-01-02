"""Checks of a finished V87 notebook: executed without errors, nothing was missing, same CSV as submission-v87.csv, report template untouched, private score blank, no hard-coded
search, no answer-computing rule and no hand-written change of a description left. Usage: python verify87.py NOTEBOOK SRC.py. Written with Claude."""
import json, re, subprocess, sys
from pathlib import Path
H = Path(__file__).resolve().parent; ROOT = H.parents[1]; nb = json.load(open(sys.argv[1])); src = lambda c: "".join(c["source"])
code = [c for c in nb["cells"] if c["cell_type"] == "code"]; source = (H / sys.argv[2]).read_text()
orig = json.loads(subprocess.run(["git", "show", "4f74a01:NLP_HW4_NTHU_115065538.ipynb"], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
template = next(src(c) for c in orig["cells"] if "Kaggle username" in src(c)).split("\n"); report = src(nb["cells"][-1]).split("\n")
it = iter(report); kept = all(any(l == t or (t and l.startswith(t)) for l in it) for t in template)  # every template line, in order
prints = "\n".join("".join(o.get("text", "")) for c in code for o in c.get("outputs", [])); text = "\n".join(src(c) for c in nb["cells"]) + json.dumps([c.get("outputs") for c in code])
private = [l for l in report if l.startswith("Your private leaderboard score:")]; public = [l for l in report if l.startswith("Your public leaderboard score:")]
score = re.search(r'(?m)^SCORE = (?:"([\d.]+)"|None)', (H / "build87nb.py").read_text())[1]; todo = re.findall(r"(\w+): (\d+) of \d+ prompts to generate", prints)
all_code = "\n".join(src(c) for c in code); models = set(re.findall(r'"(Qwen/[\w.-]+)"', all_code))
o = subprocess.run([sys.executable, str(H / "orig_text87.py"), f"v87nb/{sys.argv[2]}"], capture_output=True, text=True).stdout
original = "600 test tasks | descriptions changed: 0  | inputs changed: 0" in o and "{'7B': 0, 'thinking': 0} of 600" in o
steps = ["qwen3", "repair1", "repair2", "qwen35"] + (["second3", "second35"] if "chat_second" in source else []) + (["search"] if "chat_search" in source else []) + ["check"]  # every model step, in order
checks = {
    "code cells executed in order": [c["execution_count"] for c in code] == list(range(1, len(code) + 1)),
    "no error output": not any(o["output_type"] == "error" for c in code for o in c["outputs"]),
    f"code is {sys.argv[2]}": all(src(c).strip() in source for c in code),
    f"every prompt had a saved answer {todo}": [k for k, _ in todo] == steps and all(n == "0" for _, n in todo) and prints.count("jsonl: 0 of 631 tasks to generate") == 2 and "no answer for" not in prints,
    "no local paths": "/home/" not in text,
    "CSV identical to submission-v87.csv": (H / "run_nb/submission.csv").read_bytes() == (H.parent / "submission-v87.csv").read_bytes(),
    f"all {len(template)} template lines kept in order": kept,
    "private score left blank": private == ["Your private leaderboard score:"],
    f"public score line {public}": public == ["Your public leaderboard score:" + (f" {score}" if score else "")],
    "no hard-coded search, no output rule, no rewrite": not any(x in all_code for x in ("SEARCH_LOOP", "search_program", "_hw4_", "SHAPE_RULES", "shape_rule", "broken_rules", "def tidy", "drop_broken")),
    "test descriptions used as they are": not any(x in all_code for x in ("clarify", "WORDING_FIXES", "ARGUMENT_LIST")) and "eworded" not in prints,
    "loaded descriptions, inputs and prompts are the original ones (orig_text87.py)": original,
    f"exactly three models {sorted(models)}": models == {"Qwen/Qwen2.5-Coder-7B-Instruct", "Qwen/Qwen3-8B", "Qwen/Qwen3.5-9B"},
    "no task id in the code": not re.search(r"MBPP/\d", all_code),
    "no placeholders": "@@" not in text and "??" not in text and not re.search(r"\{[A-Z][A-Z0-9_]+\}", "\n".join(report)),
    "no e-mail address": "@gmail" not in text,
}
for k, v in checks.items(): print("OK  " if v else "FAIL", k)
sys.exit(not all(checks.values()))
