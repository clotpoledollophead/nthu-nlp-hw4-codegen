"""Measured numbers of V87 for the report -> numbers87.json. Reads the finished run (answers, winners, CSV, log), no gold answers. Sentences that need a judgement are in sentences87.json and
are written after reading the results. CPU only. Usage: numbers87.py RUN_DIR WINNERS.json RUN_LOG [SRC.py]. Written with Claude."""
import csv, json, os, re, sys
from collections import Counter
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; R = O.parent; NEW, WIN, LOG = (Path(x).resolve() for x in sys.argv[1:4]); SRC = sys.argv[4] if len(sys.argv) > 4 else "nb87_plain_src.py"; csv.field_size_limit(10**9)
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(R / "data"), HW4_OUTPUT_DIR=str(O / "v85nb/tmp"), HF_HUB_OFFLINE="1", CUDA_VISIBLE_DEVICES=""); os.environ.pop("HW4_REUSE_DIR", None); g = {"__name__": "nb"}
cells = [c for c in re.split(r"(?m)^# %%", (H / SRC).read_text())[1:] if not c.startswith(" [markdown]")]
for c in cells:
    if "def sample_coder(" in c: break
    exec(c, g)
if any("MINIMUM_OPERATIONS = " in c for c in cells): exec("MINIMUM_OPERATIONS = " + next(c for c in cells if "MINIMUM_OPERATIONS = " in c).split("MINIMUM_OPERATIONS = ")[1].split("minimum_tasks = ")[0], g)
W = {r["task_id"]: r for r in g["TASKS"]}; J = lambda p: [json.loads(l) for l in open(p)]; csvf = lambda p: {r["task_id"]: r["outputs"] for r in csv.DictReader(open(p))}; log = LOG.read_text(); N = {}
num = lambda v: float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else [num(x) for x in v] if isinstance(v, list) else {k: num(x) for k, x in v.items()} if isinstance(v, dict) else v
K = lambda s: json.dumps(num(json.loads(s)), sort_keys=True); F = csvf(NEW / "submission.csv"); win = json.load(open(WIN)); CACHE = {(t, c): o for p in (O / "v85nb/cache").glob("*.jsonl") for t, c, o, *_ in J(p)}
KNOWN = ["MBPP/" + t for t in "106 143 651 709 951 490 906 374 26 104 534 391 857 411 387 243 652 218 899 838 907 128 241 452".split()]
def same(a, b):  # like the grading: numbers may differ by 1e-9
    if isinstance(a, bool) or isinstance(b, bool): return a is b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)): return a == b or abs(a - b) <= 1e-9
    if isinstance(a, list) and isinstance(b, list): return len(a) == len(b) and all(map(same, a, b))
    if isinstance(a, dict) and isinstance(b, dict): return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    return type(a) == type(b) and a == b
for v in ("31", "77", "80", "85"):
    S = csvf(O / f"submission-v{v}.csv"); d = [t for t in S if not same(json.loads(S[t]), json.loads(F[t]))]; N["DIFF" + v] = len(d); print(f"differ from V{v}: {len(d)} | among the 24 reworded tasks: {sum(t in KNOWN for t in d)} | others: {' '.join(t[5:] for t in d if t not in KNOWN)}")
    N["DIFF" + v + "K"] = sum(t in KNOWN for t in d)
agreed = [t for t in F if win[t]["agreed"]]; searched = [t for t in F if win[t]["searched"]]; N["N_AGREE"], N["N_SEARCH"] = len(agreed), len(searched); print("agreement rule changed:", agreed, "| search step replaced:", searched)
m = re.search(r"Step (?:7|8) replaced (\d+) answers?(.*)", log); N["N_CHECK"] = int(m[1]); print("final checks:", m[0][:200])
def run(t, c): return CACHE[t, c] if (t, c) in CACHE else g["collect_outputs"](W[t], c)
ref = K(csvf(O / "submission-v85.csv")["MBPP/838"]); jobs = []
for f in ("coder_2026.jsonl", "coder_2027.jsonl", "qwen3_out.jsonl", "qwen35_out.jsonl"):
    for r in J(NEW / f):
        if (r.get("task_id") or r["id"]) == "MBPP/838": jobs += [(f, s) for s in r.get("samples") or r["texts"]]
outs = list(g["sandbox_pool"].map(lambda j: json.dumps(run("MBPP/838", g["clean_code"](j[1], W["MBPP/838"]))), jobs)); N["N838_ALL"], N["N838_OK"] = len(outs), sum(o != "[]" and K(o) == ref for o in outs)
print("838: programs of the vote that match the exhaustive search:", N["N838_OK"], "of", N["N838_ALL"], "| final answer matches:", K(F["MBPP/838"]) == ref)
for r in J(NEW / "search_out.jsonl") if "search_outputs" in g else []:
    t = r["id"]; outs = list(g["sandbox_pool"].map(lambda s: json.dumps(g["search_outputs"](W[t], g["clean_code"](s, W[t]))), r["texts"])); c = Counter(k for k in outs if k != "[]"); a = sum(k != "[]" and t in F and K(k) == K(F[t]) for k in outs)
    N["S" + t[5:]] = c.most_common(1)[0][1] if c else 0; print(f"   search {t[5:]:>4}: largest group {N['S' + t[5:]]} of {len(outs)}, equal to the final answer {a}")
p = H / "ablate87.log"
if p.exists():
    L = {m[1].strip(): int(m[2]) for m in re.finditer(r"(?m)^(.{32}) test +(\d+), dev", p.read_text())}
    rows = [("Qwen3-8B", "no Qwen3-8B"), ("7B", "no 7B"), ("Qwen3.5-9B", "no Qwen3.5-9B"), ("自我修正（兩輪）", "no self-repair"), ("較大的執行限制", "no larger limits"), ("一致規則", "no agreement rule")] + ([("搜尋步驟", "no search step")] if "chat_search" in (H / SRC).read_text() else [])
    rows = sorted([(n, L[k]) for n, k in rows] + [("最後檢查", N["N_CHECK"])], key=lambda x: -x[1]); N["ABLATION"] = "| 拿掉的部分 | 答案改變的題數（test 600 題） |\n|---|---:|\n" + "\n".join(f"| {n} | {k} |" for n, k in rows); print(N["ABLATION"])
s = H / "sentences87.json"; N.update(json.load(open(s)) if s.exists() else {}); json.dump(N, open(H / "numbers87.json", "w"), ensure_ascii=False, indent=1); print("saved", len(N), "values to numbers87.json")
