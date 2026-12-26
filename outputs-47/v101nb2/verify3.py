"""Checks of the finished notebook with step 13: executed without errors, no prompt without a saved answer, both CSVs identical to the uploaded files, step 6 = version 87, report template untouched, private score blank (or the
given one), descriptions used as they are, exactly three models, no task id in the code. For the notebook that carries its own saved answers (make3.py); these are checked too, and the line of thanks after every question.
Usage: python verify3.py NOTEBOOK [PRIVATE_SCORE] (.venv5). Written with Claude."""
import base64, io, json, os, re, subprocess, sys, tarfile
from pathlib import Path
H = Path(__file__).resolve().parent; RUN = Path(os.environ.get("RUN", H / "run_nb3")); TMP = Path(os.environ.get("TMP3", "/tmp/claude-1037/s/880155380459/scratchpad/nb3_full.py")); ROOT = H.parents[1]; nb = json.load(open(sys.argv[1])); PRIVATE = sys.argv[2] if len(sys.argv) > 2 else ""
src = lambda c: "".join(c["source"]); code = [c for c in nb["cells"] if c["cell_type"] == "code"]; ANSWERS = (H / "answers_short.tar.xz").read_bytes(); source = (H / "nb3_src.py").read_text().replace("@@SAVED_ANSWERS@@", base64.b64encode(ANSWERS).decode()); TMP.write_text(source); parts = [p.split("\n", 1)[1].strip() for p in re.split(r"(?m)^# %%", source)[1:] if not p.startswith(" [markdown]")]
orig = json.loads(subprocess.run(["git", "show", "4f74a01:NLP_HW4_NTHU_115065538.ipynb"], cwd=ROOT, capture_output=True, text=True, check=True).stdout); template = next(src(c) for c in orig["cells"] if "Kaggle username" in src(c)).split("\n"); report = src(nb["cells"][-1]).split("\n")
i = next(k for k, t in enumerate(template) if t.startswith("Language Model List:")); template[i:i + 3] = ["Answer:", "", template[i]]  # the user's order in question 1 (12-25)
it = iter(report); kept = all(any(l == t or (t and l.startswith(t)) for l in it) for t in template)  # every template line, in order
prints = "\n".join("".join(o.get("text", "")) for c in code for o in c.get("outputs", [])); text = "\n".join(src(c) for c in nb["cells"]) + json.dumps([c.get("outputs") for c in code])
private = [l for l in report if l.startswith("Your private leaderboard score:")]; public = [l for l in report if l.startswith("Your public leaderboard score:")]; todo = re.findall(r"(\w+): (\d+) of \d+ prompts to (?:generate|run)", prints); all_code = "\n".join(src(c) for c in code); models = set(re.findall(r'"(Qwen/[\w.-]+)"', all_code))
o = subprocess.run([sys.executable, str(H.parent / "v87nb/orig_text87.py"), str(TMP)], capture_output=True, text=True).stdout; original = "600 test tasks | descriptions changed: 0  | inputs changed: 0" in o
steps = ["qwen3", "repair1", "repair2", "qwen35", "check", "plain", "plain_qwen35", "plain_qwen3", *[f"plain_{x}" for x in ("header", "page", "recite", "middle", "cpp")], "hand_qwen3_think", "hand_qwen35_think", "fit_qwen3_think", "fit_qwen35_think", *[f"mend{i}_{m}_think" for m in ("q3", "q35") for i in (1, 2, 3)], "choose_names", "names_coder",
         "choose", "choose_steps", "with_rules", "without_rules", "by_steps", "every_step_think", "reverse", "think", "last_line", "exact_think", "shorten", "precedent_q35_think", "precedent_last_line", "order_rules", "order_steps", "order_think"]; same = lambda a, b: Path(a).read_bytes() == Path(b).read_bytes()
found = [m for c in code if (m := re.search(r'(?m)^SAVED_ANSWERS = "([A-Za-z0-9+/=]+)"$', src(c)))]; assert len(found) == 1; own = found[0]; archive = tarfile.open(fileobj=io.BytesIO(base64.b64decode(own[1])), mode="r:xz"); names = set(archive.getnames())
listed = set(re.findall(r'"(\w+\.jsonl?)"', re.search(r"(?s)GENERATION_FILES = \[.*?\]", "\n".join(src(c) for c in code if "GENERATION_FILES = [" in src(c)))[0])); starts = [k for k, l in enumerate(report) if re.match(r"[1-5]\. (?:\(10%\)|Generative AI Usage)", l)] + [len(report)]
thanks = [next(l for l in reversed(report[a:b]) if l.strip()) for a, b in zip(starts, starts[1:])]
checks = {
    f"the notebook carries the saved answers ({len(names)} files, {len(own[1]) / 1e6:.1f} MB of text) and uses them": base64.b64decode(own[1]) == ANSWERS and names == listed and len(names) == 44 and "USE_SAVED_ANSWERS = True\n" in src(code[0]) and "Using the saved model answers in this notebook (44 files)." in prints,
    f"a line of thanks at the end of each of the {len(thanks)} questions, all different": len(thanks) == 5 == len(set(thanks)) and all("新年快樂" in l or "新的一年" in l for l in thanks) and all("助教" in l and "辛苦" in l for l in thanks),
    "code cells executed in order": [c["execution_count"] for c in code] == list(range(1, len(code) + 1)),
    "no error output": not any(o["output_type"] == "error" for c in code for o in c["outputs"]),
    f"all {len(code)} code cells equal nb3_src.py with the saved answers": [src(c).strip() for c in code] == parts,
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
