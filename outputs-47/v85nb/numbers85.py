"""Measured numbers for V85's report -> numbers85.json. Counts come from the saved answers (V80's: ../v80nb/reuse, V85's: run_gen4), the search counts from run_gen4 and stab/, the
ablation from ablate85.log. Sentences that need a judgement are in SENTENCES below and are written after reading the results. CPU only. Written with Claude."""
import csv, json, os, re, sys
from collections import Counter
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; R = O.parent; NEW = H / "run_gen4"; csv.field_size_limit(10**9)
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(R / "data"), HW4_OUTPUT_DIR=str(H / "tmp"), HF_HUB_OFFLINE="1", CUDA_VISIBLE_DEVICES=""); os.environ.pop("HW4_REUSE_DIR", None); g = {"__name__": "nb"}
cells = [c for c in re.split(r"(?m)^# %%", (H / "nb85_src.py").read_text())[1:] if not c.startswith(" [markdown]")]
for c in cells:
    if "def sample_coder(" in c: break
    exec(c, g)
exec("MINIMUM_OPERATIONS = " + next(c for c in cells if "MINIMUM_OPERATIONS = " in c).split("MINIMUM_OPERATIONS = ")[1].split("minimum_tasks = ")[0], g)
W = {r["task_id"]: r for r in g["TASKS"]}; J = lambda p: [json.loads(l) for l in open(p)]; csvf = lambda p: {r["task_id"]: r["outputs"] for r in csv.DictReader(open(p))}
F80, F85 = csvf(O / "submission-v80.csv"), csvf(NEW / "submission.csv")
num = lambda v: float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else [num(x) for x in v] if isinstance(v, list) else {k: num(x) for k, x in v.items()} if isinstance(v, dict) else v
K = lambda s: json.dumps(num(json.loads(s)), sort_keys=True); N = {}
diff = [t for t in F80 if K(F80[t]) != K(F85[t])]; N["N_DIFF"] = len(diff); win = json.load(open(H / "w85_final.json")); agreed = [t for t in F85 if win[t]["agreed"]]; N["N_AGREE"] = len(agreed)
print("differ from V80:", [(t, F80[t][:80], F85[t][:80]) for t in diff], "| agreement changed:", agreed)
T = ["MBPP/" + t for t in "951 143 26 857 243 709 490 391 906 104 411 106 651 387 534 374".split()]
CACHE = {(t, c): o for p in (H / "cache").glob("*.jsonl") for t, c, o, *_ in J(p)}  # program runs stored by cache85.py
def run(t, c): return CACHE[t, c] if (t, c) in CACHE else g["collect_outputs"](W[t], c)
def counts(d):
    files = [("coder_2026.jsonl", 0), ("coder_2027.jsonl", 0), ("qwen3_out.jsonl", 1), ("qwen35_out.jsonl", 2)]; C = {t: [0, 0, 0] for t in T}; n = {t: [0, 0, 0] for t in T}; jobs = []
    for f, m in files:
        for r in J(d / f):
            t = r.get("task_id") or r["id"]
            if t in C: jobs += [(t, m, s) for s in r.get("samples") or r["texts"]]
    outs = list(g["sandbox_pool"].map(lambda j: json.dumps(run(j[0], g["clean_code"](j[2], W[j[0]]))), jobs))
    for (t, m, _), o in zip(jobs, outs): n[t][m] += 1; C[t][m] += o != "[]" and K(o) == K(F85[t])
    assert all(v == [40, 4, 4] for v in n.values()), n; return C
b, a = counts(O / "v80nb/reuse"), counts(NEW)
for t in T: N["B" + t[5:]], N["A" + t[5:]] = ("／".join(map(str, x[t])) for x in (b, a)); print(f"   {t[5:]:>4}  {N['B' + t[5:]]:>9} -> {N['A' + t[5:]]}")
share = lambda x: sum(c * w for c, w in zip(x, (1, 10, 0))) / 80  # share of the votes of the 7B and Qwen3-8B (before self-repair)
print("more than half of the 7B's and Qwen3-8B's votes: before", sum(share(b[t]) > 0.5 for t in T), "after", sum(share(a[t]) > 0.5 for t in T), "| at least 90%: before", sum(share(b[t]) >= 0.9 for t in T), "after", sum(share(a[t]) >= 0.9 for t in T))
S = {}
for name, p in (("S", NEW / "search_out.jsonl"), ("T", H / "stab/out.jsonl")):
    for r in J(p) if p.exists() else []:
        t = r["id"].split("#")[0]
        if t.startswith("val/"): continue
        ref = K(F85[t]) if t in F85 else None; outs = list(g["sandbox_pool"].map(lambda s: json.dumps(g["search_outputs"](W[t], g["clean_code"](s, W[t]))), r["texts"])); c = Counter(k for k in outs if k != "[]")
        S.setdefault((name, t[5:]), []).append((sum(k != "[]" and K(k) == ref for k in outs) if ref else 0, c.most_common(1)[0][1] if c else 0)); print("  ", name, r["id"], "like the final answer:", S[name, t[5:]][-1][0], "| largest group:", S[name, t[5:]][-1][1])
for t in ("838", "386", "218", "689"):
    if ("S", t) in S: N["S" + t] = S["S", t][0][0]
    if ("T", t) in S: N["T" + t] = "、".join(str(x[0]) for x in S["T", t])
if (H / "ablate85.log").exists():
    L = {m[1].strip(): int(m[2]) for m in re.finditer(r"(?m)^(.{32}) test +(\d+), dev", (H / "ablate85.log").read_text())}
    rows = [("Qwen3-8B", "no Qwen3-8B"), ("7B", "no 7B"), ("用詞說明", "no wording fixes"), ("Qwen3.5-9B", "no Qwen3.5-9B"), ("自我修正（兩輪）", "no self-repair"), ("較大的執行限制", "no larger limits"), ("一致規則", "no agreement rule"), ("搜尋步驟", "no search step")]
    rows = sorted(((n, L[k]) for n, k in rows), key=lambda x: -x[1]) + [("最後檢查", int(re.search(r"Step 7 replaced (\d+) answers", (H / "pass2_run.log").read_text())[1]))]
    N["ABLATION"] = "| 拿掉的部分 | 答案改變的題數（test 600 題） |\n|---|---:|\n" + "\n".join(f"| {n} | {k} |" for n, k in rows); print(N["ABLATION"])
old = json.load(open(H / "numbers85.json")) if (H / "numbers85.json").exists() else {}
sent = json.load(open(H / "sentences85.json")) if (H / "sentences85.json").exists() else {}
N.update(sent); missing = sorted(set(old) - set(N)); json.dump(N, open(H / "numbers85.json", "w"), ensure_ascii=False, indent=1); print("still missing:", missing)
