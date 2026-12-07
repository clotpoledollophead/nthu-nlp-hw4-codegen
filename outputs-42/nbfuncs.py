"""Load the V28 notebook's prompt, sandbox and repair functions (V21 prompt when spec=None) without running it."""
# Generative AI usage: written with help from Claude (Anthropic).
import ast, json, os
from pathlib import Path
ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
os.environ.setdefault("HW4_DATA_DIR", str(ROOT / "data")); os.environ.setdefault("HW4_OUTPUT_DIR", str(ROOT / "outputs-42"))
_nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-28.ipynb").read_text())
_src = lambda i: "".join(_nb["cells"][i]["source"])
g = {}


def _defs(i, names=None, assigns=()):
    t = ast.parse(_src(i)); keep = []
    for n in t.body:
        if isinstance(n, (ast.Import, ast.ImportFrom)) or (isinstance(n, ast.FunctionDef) and (names is None or n.name in names)):
            keep.append(n)
        elif isinstance(n, ast.Assign) and any(isinstance(x, ast.Name) and x.id in assigns for x in n.targets):
            keep.append(n)
    exec(compile(ast.Module(body=keep, type_ignores=[]), f"cell{i}", "exec"), g)


exec(_src(3), g); exec(_src(5), g); exec(_src(9), g); exec(_src(10), g)
_defs(12, {"passes_dev", "assert_inputs"}, ("DEV_RUNNER",))
_defs(14, {"call_text", "error_message", "repair_messages"}, ("ERROR_RUNNER",))
