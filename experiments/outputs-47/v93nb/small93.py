"""End-to-end test of the final notebook with the real models: the saved answers of 20 test tasks and 4 dev tasks are left out, so that every step generates theirs from scratch, all other prompts use the saved answers. Also the wording step runs live.
prep: writes small_reuse/ and nb93_small.ipynb (only change: the list of saved files is taken without wording_out.json). check: compares the CSV with version 93's. The tasks are drawn at random (seed 93): 6 exact tasks with a new result by hand (step 8b), 5 with neutral
headers (8c), 4 whose decision was close (asked once more), 5 short ones with different results. Usage: small93.py prep|check [NOTEBOOK]. Written with Claude."""
import csv, json, random, shutil, sys
from pathlib import Path
H = Path(__file__).resolve().parent; R = H / "reuse_final"; T = H / "small_reuse"; OUT = H / "run_small"
def rows(p): return [json.loads(l) for l in open(p) if l.strip()]
def tid(r): return (r.get("id") or r["task_id"]).split("|")[0]
def chosen():
    r = random.Random(93); ids = lambda f: sorted({tid(x) for x in rows(R / f)}) if (R / f).exists() else []; hand, names, again, wide, exact = (ids(f) for f in ("fit_qwen3_think_out.jsonl", "names_coder_out.jsonl", "again_out.jsonl", "choose_out.jsonl", "hand_qwen3_think_out.jsonl")); dev = [x["task_id"] for x in rows(H.parents[1] / "data/dev.jsonl")]
    a = r.sample(hand, 6); b = r.sample([t for t in names if t not in a], min(5, len([t for t in names if t not in a]))); c = r.sample(x := [t for t in again if t not in a + b and t in exact], min(4, len(x))); d = r.sample([t for t in wide if t not in exact], 5); return a, b, c, d, r.sample(dev, 4)
def read(p): return {x["task_id"]: x for x in csv.DictReader(open(p, encoding="utf-8-sig", newline=""))}
A, B, C, S, D = chosen(); ALL = {*A, *B, *C, *S, *D}
if sys.argv[1] == "prep":
    if T.exists(): shutil.rmtree(T)  # own folder of this script
    if OUT.exists(): shutil.rmtree(OUT)
    T.mkdir(); OUT.mkdir()
    for f in sorted(R.glob("*_out.jsonl")) + sorted(R.glob("coder_*.jsonl")):
        L = [l for l in open(f) if l.strip()]; K = [l for l in L if tid(json.loads(l)) not in ALL]; (T / f.name).write_text("".join(K)); print(f.name, len(L), "->", len(K))
    nb = json.load(open(sys.argv[2] if len(sys.argv) > 2 else H / "nb93.ipynb")); n = 0
    for c in nb["cells"]:
        s = "".join(c["source"]); t = s.replace(', "wording_out.json"]', "]"); n += s != t; c["source"] = t.splitlines(True)
    assert n == 1; json.dump(nb, open(H / "nb93_small.ipynb", "w"), ensure_ascii=False, indent=1); print("hand", A, "names", B, "again", C, "short", S, "dev", D)
else:
    new, old, v87 = read(OUT / "submission.csv"), read(H.parent / "submission-v93.csv"), read(H.parent / "submission-v87.csv"); d = [t for t in old if new[t] != old[t]]
    print(len(new), "rows; other tasks changed:", [t for t in d if t not in ALL], "| new answers for the 20 test tasks: same as version 93", sum(t not in d for t in A + B + C + S), "changed", [(t, "= V87" if new[t] == v87[t] else "new") for t in d if t in ALL])
