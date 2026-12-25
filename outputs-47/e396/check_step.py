"""Does the draft of the notebook step build exactly the prompts whose answers are saved? Runs the first cells' definitions that it needs with stand-ins for the workers. Written with Claude."""
import re, json, ast, csv, os, sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent; src = (O / "v98nb/nb98_src.py").read_text(); J = lambda p: [json.loads(l) for l in open(O / p)]
read = lambda f: [json.loads(l) for l in open(O.parent / "data" / f, encoding="utf-8-sig") if l.strip()]; TRAIN, DEV, TEST = read("train.jsonl"), read("dev.jsonl"), read("test.jsonl"); by_id = {r["task_id"]: r for r in TEST}
code = src[src.index("def assert_inputs(row):"):src.index("TRAIN = read_jsonl")]; exec(code)
for r in TRAIN + DEV: r["inputs"] = assert_inputs(r)
EXAMPLES = TRAIN + DEV; own = json.load(open(O / "v89nb/own89.json")); EXACT_ROWS = [r for r in TEST if not own[r["task_id"]]]; words = lambda text: set(re.findall(r"[a-z]+", text.lower())); QWEN3 = "q3"; ASK = {}
def run_qwen(name, model, prompts, extra, required=True):
    ASK[name] = {i: m for i, m, *_ in prompts}; A = {r["id"]: r for r in J("val63/rw_out.jsonl")}; return {i: A[i] for i, *_ in prompts}
def run_compare(name, kind, prompts, model=None):
    ASK[name] = prompts; A = {r["id"]: r for r in J("e308/out308.jsonl")}; return {i: A.get(i, {"texts": []}) for i in prompts}
RUNS = {r["task_id"]: r["task_id"] not in {"MBPP/590", "MBPP/737", "MBPP/758", "MBPP/787", "MBPP/794", "MBPP/803"} for r in EXAMPLES}
exec((O / "e396/precedent_step.py").read_text())
for name, f in (("exact_think", "val63/rw_in.jsonl"), ("shorten", "e308/in308.jsonl")):
    S = {r["id"]: r["messages"] for r in J(f)}; same = [i for i in ASK[name] if S.get(i) == ASK[name][i]]; print(name, len(ASK[name]), "prompts,", len(S), "saved,", len(same), "equal")
    bad = [i for i in ASK[name] if S.get(i) != ASK[name][i]]
    if bad:
        a, b = json.dumps(S.get(bad[0])), json.dumps(ASK[name][bad[0]]); k = next((n for n, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b))); print("  first difference", bad[0], "\n  saved:", a[max(0, k - 120):k + 160], "\n  new  :", b[max(0, k - 120):k + 160])
print("pairs with both wordings:", len(BOTH))
S = json.load(open(O / "v89nb/cache/lab89.json")); line = lambda x: " ".join(re.sub(r"https?://\S+", "", x.split("\n\nImplement")[0]).split()); P = {t: (line(S["style"][t]["prompt"]), line(S["orig"][t]["prompt"])) for t in S["orig"]}; P = {t: p for t, p in P.items() if len(p[1]) < 260 and p[0] != p[1]}
B = {t: (a, b) for t, a, b, _ in BOTH}; print("experiment", len(P), "| draft", len(B), "| only experiment:", [(t, P[t]) for t in P if t not in B][:5], "| only draft:", [(t, B[t]) for t in B if t not in P][:8]); print("different:", [(t, P[t], B[t]) for t in P if t in B and P[t] != B[t]][:6])
