"""Checks of the finished notebook with step 13: executed without errors, no prompt without a saved answer, both CSVs identical to the uploaded files, step 6 = version 87, report template untouched, private score blank (or the
given one), descriptions used as they are, exactly three models, no task id in the code. Usage: python verify2.py NOTEBOOK [PRIVATE_SCORE] (.venv5). Written with Claude."""
import json, os, re, subprocess, sys
from pathlib import Path
H = Path(__file__).resolve().parent; RUN = Path(os.environ.get("RUN", H / "run_nb")); ROOT = H.parents[1]; nb = json.load(open(sys.argv[1])); PRIVATE = sys.argv[2] if len(sys.argv) > 2 else ""
src = lambda c: "".join(c["source"]); code = [c for c in nb["cells"] if c["cell_type"] == "code"]; source = (H / "nb2_src.py").read_text(); parts = [p.split("\n", 1)[1].strip() for p in re.split(r"(?m)^# %%", source)[1:] if not p.startswith(" [markdown]")]
orig = json.loads(subprocess.run(["git", "show", "4f74a01:NLP_HW4_NTHU_115065538.ipynb"], cwd=ROOT, capture_output=True, text=True, check=True).stdout); template = next(src(c) for c in orig["cells"] if "Kaggle username" in src(c)).split("\n"); report = src(nb["cells"][-1]).split("\n")
i = next(k for k, t in enumerate(template) if t.startswith("Language Model List:")); template[i:i + 3] = ["Answer:", "", template[i]]  # the user's order in question 1 (12-25)
it = iter(report); kept = all(any(l == t or (t and l.startswith(t)) for l in it) for t in template)  # every template line, in order
prints = "\n".join("".join(o.get("text", "")) for c in code for o in c.get("outputs", [])); text = "\n".join(src(c) for c in nb["cells"]) + json.dumps([c.get("outputs") for c in code])
private = [l for l in report if l.startswith("Your private leaderboard score:")]; public = [l for l in report if l.startswith("Your public leaderboard score:")]; todo = re.findall(r"(\w+): (\d+) of \d+ prompts to (?:generate|run)", prints); all_code = "\n".join(src(c) for c in code); models = set(re.findall(r'"(Qwen/[\w.-]+)"', all_code))
o = subprocess.run([sys.executable, str(H.parent / "v87nb/orig_text87.py"), "v101nb2/nb2_src.py"], capture_output=True, text=True).stdout; original = "600 test tasks | descriptions changed: 0  | inputs changed: 0" in o
steps = ["qwen3", "repair1", "repair2", "qwen35", "check", "plain", "plain_qwen35", "plain_qwen3", *[f"plain_{x}" for x in ("header", "page", "recite", "middle", "cpp")], "hand_qwen3_think", "hand_qwen35_think", "fit_qwen3_think", "fit_qwen35_think", *[f"mend{i}_{m}_think" for m in ("q3", "q35") for i in (1, 2, 3)], "choose_names", "names_coder",
         "choose", "choose_steps", "with_rules", "without_rules", "by_steps", "every_step_think", "reverse", "think", "last_line", "exact_think", "shorten", "precedent_q35_think", "precedent_last_line", "order_rules", "order_steps", "order_think"]; same = lambda a, b: Path(a).read_bytes() == Path(b).read_bytes()
checks = {
    "code cells executed in order": [c["execution_count"] for c in code] == list(range(1, len(code) + 1)),
    "no error output": not any(o["output_type"] == "error" for c in code for o in c["outputs"]),
    f"all {len(code)} code cells equal nb2_src.py": [src(c).strip() for c in code] == parts,
    f"every prompt had a saved answer ({len(todo)} steps)": [k for k, _ in todo] == steps and all(n == "0" for _, n in todo) and prints.count("jsonl: 0 of 631 tasks to generate") == 2 and "no answer for" not in prints,
    "no local paths": "/home/" not in text,
    "main CSV identical to submission-v101.csv": same(RUN / "submission.csv", H.parent / "submission-v101.csv"),
    "second CSV identical to second101_order.csv": same(RUN / "submission_second.csv", H.parent / "e420/second101_order.csv"),
    "answers after step 6 identical to submission-v87.csv": same(RUN / "submission_v87.csv", H.parent / "submission-v87.csv"),
    "step 13 changes 534 and 490 only": "changed: MBPP/534\n" in prints and "changed: MBPP/490\n" in prints,
    f"all {len(template)} template lines kept in order": kept,
    f"private score line {private}": private == ["Your private leaderboard score:" + (f" {PRIVATE}" if PRIVATE else "")],
    f"public score line {public}": public == ["Your public leaderboard score: 0.9650"],
    "no hard-coded search, no output rule, no rewrite": not any(x in all_code for x in ("SEARCH_LOOP", "search_program", "_hw4_", "SHAPE_RULES", "shape_rule", "broken_rules", "def tidy", "drop_broken", "clarify", "WORDING_FIXES", "ARGUMENT_LIST")) and "eworded" not in prints,
    "loaded descriptions and inputs are the original ones (orig_text87.py)": original,
    f"exactly three models {sorted(models)}": models == {"Qwen/Qwen2.5-Coder-7B-Instruct", "Qwen/Qwen3-8B", "Qwen/Qwen3.5-9B"},
    "no task id in the code": not re.search(r"MBPP/\d", all_code),
    "no placeholders": "@@" not in text and "??" not in "\n".join(report) and not re.search(r"\{[A-Z][A-Z0-9_]+\}", "\n".join(report)),
    "no e-mail address": "@gmail" not in text,
}
for k, v in checks.items(): print("OK  " if v else "FAIL", k)
sys.exit(not all(checks.values()))
