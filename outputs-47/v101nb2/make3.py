"""The notebook that carries its own saved answers: nb2_src.py (steps 1 to 13, unchanged) plus a switch in the first code cell, a new cell with the saved answers, and the lines that unpack them.
Usage: make3.py -> nb3_src.py (with a placeholder instead of the answers) and nb3.ipynb (with the answers of answers_short.tar.xz, see pack_answers.py). Written with Claude."""
import base64, re
from pathlib import Path
import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell
H = Path(__file__).resolve().parent; s = (H / "nb2_src.py").read_text(encoding="utf-8"); MARK = "@@SAVED_ANSWERS@@"


def sub(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)


sub("""import subprocess
import sys

# vLLM pins its own PyTorch""", """import subprocess
import sys

# True: start from the saved model answers in the next code cell. No model and no GPU is needed, and both submission files
# come out exactly as submitted (about 13 minutes). False: the three models write every answer again (about 13 hours on two
# 24 GB GPUs; sampling is random, so a few answers will differ).
USE_SAVED_ANSWERS = True

# vLLM pins its own PyTorch""")
sub("""                   check=True)
    env_dir = os.path.dirname(os.path.dirname(VLLM_PYTHON))
    subprocess.run([sys.executable, "-m", "uv", "venv", "--python", "3.12", env_dir], check=True)
    subprocess.run([sys.executable, "-m", "uv", "pip", "install", "--python", VLLM_PYTHON, "vllm==0.35.0"], check=True)

# %% [markdown]
""", """                   check=True)
    if not USE_SAVED_ANSWERS:  # vLLM is only needed when the models run
        env_dir = os.path.dirname(os.path.dirname(VLLM_PYTHON))
        subprocess.run([sys.executable, "-m", "uv", "venv", "--python", "3.12", env_dir], check=True)
        subprocess.run([sys.executable, "-m", "uv", "pip", "install", "--python", VLLM_PYTHON, "vllm==0.35.0"], check=True)

# %% [markdown]
## 0. Saved model answers

# %%
# The answers of the three models to every prompt of this notebook: a tar.xz archive with 44 files, written as base64 text.
# Of every answer it keeps the part that the notebook reads (the program, the probabilities or the final choice); the complete
# answers are in the GitHub repository. With USE_SAVED_ANSWERS = False this cell is not needed and can be deleted.
SAVED_ANSWERS = "MARK"

# %% [markdown]
""".replace('"MARK"', f'"{MARK}"'))
sub("import ast\nimport builtins\nimport csv\nimport gc\nimport itertools\n", "import ast\nimport base64\nimport builtins\nimport csv\nimport gc\nimport io\nimport itertools\n")
sub("import shutil\nimport textwrap\n", "import shutil\nimport tarfile\nimport textwrap\n")
sub("""# Optional: start from saved model answers. Prompts that already have an answer in these files are not generated again,
# which also makes an interrupted run resumable.
""", """# Prompts that already have an answer in these files are not generated again, which also makes an interrupted run resumable.
# The saved answers come from the cell above, or from a folder with the same files (HW4_REUSE_DIR).
""")
sub("""REUSE_DIR = os.environ.get("HW4_REUSE_DIR")
if REUSE_DIR:
    for name in GENERATION_FILES:
        shutil.copyfile(Path(REUSE_DIR) / name, OUTPUT_DIR / name)
    print("Reusing saved model answers:", ", ".join(GENERATION_FILES))
""", """REUSE_DIR = os.environ.get("HW4_REUSE_DIR")
SAVED_MARK = OUTPUT_DIR / "saved_answers_used.txt"
if REUSE_DIR:
    for name in GENERATION_FILES:
        shutil.copyfile(Path(REUSE_DIR) / name, OUTPUT_DIR / name)
    SAVED_MARK.write_text(f"answers from {REUSE_DIR}\\n")
    print("Reusing saved model answers:", ", ".join(GENERATION_FILES))
elif USE_SAVED_ANSWERS:
    with tarfile.open(fileobj=io.BytesIO(base64.b64decode(SAVED_ANSWERS)), mode="r:xz") as archive:
        for name in GENERATION_FILES:
            (OUTPUT_DIR / name).write_bytes(archive.extractfile(name).read())
    SAVED_MARK.write_text("answers from the notebook\\n")
    print(f"Using the saved model answers in this notebook ({len(GENERATION_FILES)} files).")
else:  # a folder with saved answers would leave nothing to generate
    assert not SAVED_MARK.exists(), f"{OUTPUT_DIR} still holds saved answers; choose an empty folder (HW4_OUTPUT_DIR)."
""")
# the introduction and the text of step 9 say what this version does and how its outputs were made
def passage(a, b, new):
    """Replaces the text from a up to b (b stays)."""
    global s; assert s.count(a) == 1, (s.count(a), a[:90]); i = s.index(a); s = s[:i] + new + s[s.index(b, i):]


passage(" Every rule serves a kind of task:", " All three models are used", "")
passage("Public leaderboard: ", "**Hardware:**", "Public leaderboard: 0.9650 for both files. The report is at the end of the notebook.\n\n")
passage("**How the saved outputs were produced:**", "# %%", "**How the outputs were produced:** the notebook holds the answers of the three models (`SAVED_ANSWERS`), so running it as it is "
        "needs no GPU and takes about 13 minutes. Everything else (prompts, sandbox execution, voting, dev scores and the CSVs) is computed in the notebook. The saved answers were collected over "
        "several versions. Whenever a prompt changed, it was answered again, so every answer belongs to the prompt that this notebook builds. With `USE_SAVED_ANSWERS = False`, all steps run from "
        "scratch (about 13 hours on two GPUs), and sampling differences can change a few answers.\n\n")
passage(" The first list had 44 rules;", " They are not chosen by hand", "")
(H / "nb3_src.py").write_text(s, encoding="utf-8")
code = [p.split("\n", 1)[1].strip("\n") for p in re.split(r"(?m)^# %%", s)[1:] if not p.startswith(" [markdown]")]
nb = nbformat.read(H / "nb2.ipynb", as_version=4); old = [c for c in nb.cells if c.cell_type == "code"]; assert len(code) == len(old) + 1
first = nb.cells.index(old[0]); head, cell = new_markdown_cell("## 0. Saved model answers"), new_code_cell("")
head["id"], cell["id"] = "saved-head", "saved-answers"; cell["metadata"] = {"jupyter": {"source_hidden": True}}; nb.cells[first + 1:first + 1] = [head, cell]
cells = [c for c in nb.cells if c.cell_type == "code"]; print("changed code cells:", [(k, len(c.source), len(t)) for k, (c, t) in enumerate(zip(cells, code)) if c.source.strip() != t.strip()])
text = base64.b64encode((H / "answers_short.tar.xz").read_bytes()).decode()
for c, t in zip(cells, code):
    if c.source.strip() != t.strip(): c.source = t.replace(MARK, text)
    c.outputs, c.execution_count = [], None
assert len({c["id"] for c in nb.cells}) == len(nb.cells); nbformat.validate(nb); nbformat.write(nb, H / "nb3.ipynb"); print(len(nb.cells), "cells,", len(code), "with code,", (H / "nb3.ipynb").stat().st_size, "bytes")
