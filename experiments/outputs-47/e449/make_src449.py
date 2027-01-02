"""E449: version 101, but step 11 (slower look) also asks the comparisons of short descriptions that are on the list in the variable ASK449, {MODE: [[task, other result], ...]} (ask449.py). Same prompt, same model. Usage: make_src449.py -> src449.py. Generative AI usage: written with help from Claude."""
from pathlib import Path
H = Path(__file__).resolve().parent; s = (H.parent / "v101nb/nb101_src.py").read_text(); a = '''CLOSE = [key for key in PAIRS if possible(key) and evidence(key) >= math.log(1 / 9)]
'''; assert s.count(a) == 1
s = s.replace(a, a + '''ASK449 = json.loads(Path(os.environ["ASK449"]).read_text()).get(Path(os.environ["HW4_OUTPUT_DIR"]).name.split("_")[1], [])
CLOSE += [key for key in PAIRS if key not in CLOSE and key.split("|")[0] in OWN_WORDING and [key.split("|")[0], PAIRS[key]["key"]] in ASK449]
'''); (H / "src449.py").write_text(s); print("src449.py", len(s))
