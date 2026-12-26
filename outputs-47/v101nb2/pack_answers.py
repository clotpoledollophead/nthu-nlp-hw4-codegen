"""Packs the saved model answers for the notebook itself: of every answer only the part that the notebook reads (the program, the last line with a choice, the probabilities). Every single text is
checked with the notebook's own parsing function: if the short form gave anything else, the whole text would be kept. The complete answers stay in saved_answers.tar.xz.
Usage: .venv5/bin/python -W ignore pack_answers.py OUT.tar.xz (reads reuse_final/). Written with Claude."""
import ast, builtins, io, json, lzma, re, sys, tarfile, textwrap
from pathlib import Path
H = Path(__file__).resolve().parent; SOURCE = H / "reuse_final"; FENCE = "`" * 3; DATA = H.parents[1] / "data"
ns = dict(ast=ast, json=json, re=re, textwrap=textwrap, builtins=builtins, QWEN3="", QWEN35="", CODER="", CODER_VLLM="")
for part in re.split(r"(?m)^# %%", (H / "nb2_src.py").read_text(encoding="utf-8"))[1:]:
    if part.startswith(" [markdown]"): continue
    for node in ast.parse(part.split("\n", 1)[1]).body:
        names = {t.id for t0 in getattr(node, "targets", []) for t in ast.walk(t0) if isinstance(t, ast.Name)}
        if isinstance(node, ast.FunctionDef) or names & {"FENCED_CODE", "THINK_BLOCK", "STANDARD_MODULES", "STANDARD_NAMES", "FENCE"}: exec(compile(ast.Module([node], []), "notebook", "exec"), ns)
clean, recalled, defines, says_yes = ns["clean_code"], ns["recalled_program"], ns["defines_entry"], ns["says_yes"]
ROW = {r["task_id"]: r for name in ("train", "dev", "test") for r in map(json.loads, open(DATA / f"{name}.jsonl", encoding="utf-8-sig"))}
last = lambda pattern: lambda text: (re.findall(pattern, text) or [None])[-1]
CUT = lambda text: re.split(r"\n(?:# (?:Task|Function|Call):|\x60{3})", text)[0].strip("\n")
RULES, LETTER = last(r"(?im)^\W*rules\W*:\W*(.*)$"), last(r"(?i)answer\W{0,6}(?:result\W{0,3})?([AB])\b")
checked = whole = 0


def keep(text, short, read):
    global checked, whole
    checked += 1
    if read(short) == read(text): return short
    whole += 1; return text


def recall_part(form, text):
    if form in ("recite", "cpp"):
        _, found, code = text.partition(FENCE + "python\n"); return FENCE + "python\n" + code.split("\n" + FENCE)[0].rstrip("\n") if found else ""
    if form == "middle": text = re.split(r"<\||\n# Driver|\nif __name__", text)[0]
    return text.split("\n" + FENCE)[0].rstrip("\n")


def shorten(kind, record):
    row = ROW.get(record.get("id", record.get("task_id")).split("|")[0]); program = lambda text: clean(text, row); record.pop("think_tokens", None)
    if "samples" in record: record["samples"] = [keep(t, program(t).rstrip("\n"), program) for t in record["samples"]]; return record
    if "p" in record and "texts" in record: record["texts"] = []  # comparisons: only the probabilities are read
    short = None
    if kind in ("qwen3", "qwen35", "repair1", "repair2", "check", "every_step_think") or kind.startswith(("fit_", "mend")): short = lambda t: (program(t).rstrip("\n"), program)
    elif kind == "names_coder":
        solve = dict(row, entry_point="solve"); own = lambda text: clean(text, solve); short = lambda t: (own(t).rstrip("\n") if defines(own(t), solve) else t, own)
    elif kind in ("plain", "plain_qwen3", "plain_qwen35"): short = lambda t: (CUT(t), CUT)
    elif kind.startswith("plain_"): short = lambda t: (recall_part(kind[6:], t), lambda text: recalled(kind[6:], row, text))
    elif kind == "choose": short = lambda t: ("" if RULES(t) is None else "Rules: " + RULES(t), RULES)
    elif kind == "choose_steps": short = lambda t: ("Answer: " + ("yes" if says_yes(t) else "no"), says_yes)
    elif kind in ("think", "order_think", "precedent_q35_think"): short = lambda t: ("" if LETTER(t) is None else "Answer: " + LETTER(t), LETTER)
    if short: record["texts"] = [keep(t, *short(t)) for t in record["texts"]]
    return record


def pack(out):
    files = {}
    for path in sorted(SOURCE.iterdir()):
        files[path.name] = path.read_bytes() if path.suffix == ".json" else "".join(
            json.dumps(shorten(path.name.replace("_out.jsonl", ""), json.loads(line)), ensure_ascii=False, separators=(",", ":")) + "\n" for line in open(path, encoding="utf-8")).encode()
    tar = io.BytesIO()
    with tarfile.open(fileobj=tar, mode="w", format=tarfile.USTAR_FORMAT) as archive:
        for name in sorted(files, key=lambda n: (not n.startswith(("coder", "qwen", "repair", "check")), not n.startswith(("plain", "names")), n)):
            info = tarfile.TarInfo(name); info.size = len(files[name]); archive.addfile(info, io.BytesIO(files[name]))
    data = lzma.compress(tar.getvalue(), format=lzma.FORMAT_XZ, filters=[dict(id=lzma.FILTER_LZMA2, preset=9 | lzma.PRESET_EXTREME, dict_size=64 << 20, lc=4, lp=0, pb=0)])
    Path(out).write_bytes(data)
    print(f"{len(files)} files, {sum(map(len, files.values())):,} bytes -> {len(data):,}; {checked:,} texts checked, {whole} kept whole")


if __name__ == "__main__": pack(sys.argv[1])
