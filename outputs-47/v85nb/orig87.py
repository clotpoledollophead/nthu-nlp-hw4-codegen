"""How the vote looks for the 24 tasks when every model sees the ORIGINAL description (user, 12-23: test descriptions may not be changed by hand). For each task: the output groups of the
7B (40), Qwen3-8B after repair (4), Qwen3-8B first (4) and Qwen3.5-9B (4), and where V85's answer stands. Saved answers only. No gold labels. Written with Claude."""
import json, os, re, csv
from collections import Counter, defaultdict
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; R = O.parent; csv.field_size_limit(10**9)
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(R / "data"), HW4_OUTPUT_DIR=str(H / "tmp"), HF_HUB_OFFLINE="1", CUDA_VISIBLE_DEVICES=""); os.environ.pop("HW4_REUSE_DIR", None); g = {"__name__": "nb"}
for c in re.split(r"(?m)^# %%", (H / "nb85_src.py").read_text())[1:]:
    if c.startswith(" [markdown]"): continue
    if "def sample_coder(" in c: break
    exec(c, g)
J = lambda p: [json.loads(l) for l in open(p)]; W = {json.loads(l)["task_id"]: json.loads(l) for l in open(R / "data/test.jsonl")}; F = {r["task_id"]: r["outputs"] for r in csv.DictReader(open(O / "submission-v85.csv"))}
num = lambda v: float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else [num(x) for x in v] if isinstance(v, list) else {k: num(x) for k, x in v.items()} if isinstance(v, dict) else v
K = lambda o: json.dumps(num(o), sort_keys=True); old = {}
def load(d, coder, first, fixed, q35, ids):
    files = {f: J(O / d / f) for f in (*coder, first, *fixed, q35)}
    for t in ids:
        t = "MBPP/" + t; row = W[t]; cc = lambda x: g["clean_code"](x, row)
        c = [cc(s) for f in coder for r in files[f] if r["task_id"] == t for s in r["samples"]]; f1 = [cc(s) for r in files[first] if r["id"] == t for s in r["texts"]]
        fx = {r["id"]: cc(r["texts"][0]) for f in fixed for r in files[f] if r["id"].split("|")[0] == t}
        old[t] = dict(c7=c, q3=[fx.get(f"{t}|{j}") or k for j, k in enumerate(f1)], q3first=f1, q35=[cc(s) for r in files[q35] if r["id"] == t for s in r["texts"]])
load("v80nb/reuse", ("coder_2026.jsonl", "coder_2027.jsonl"), "qwen3_out.jsonl", ("repair1_out.jsonl", "repair2_out.jsonl"), "qwen35_out.jsonl", "106 143 651 709 951 490 906 374 26 104 534 391 857 411 387 243".split())
load("v69", ("s2_2026.jsonl", "s2_2027.jsonl"), "q4_out.jsonl", ("q5_out.jsonl",), "q35.jsonl", "652 218 899 838 907".split())
load("v61", ("s2_2026.jsonl", "s2_2027.jsonl"), "q4_out.jsonl", ("q5_out.jsonl",), "../v65/q4_out.jsonl", "128 241 452".split())
if __name__ == "__main__":
    for t, m in old.items():
        G = defaultdict(Counter)
        for name, codes in m.items():
            for o in g["sandbox_pool"].map(lambda c: g["collect_outputs"](W[t], c), codes):
                if o: G[K(o)][name] += 1
        w = lambda c: c["c7"] + 10 * (c["q3"] + c["q35"]); top = sorted(G.items(), key=lambda x: -w(x[1])); mine = K(json.loads(F[t])); m = G.get(mine, Counter())
        print(f"\n{t[5:]:>4} {' '.join(W[t]['prompt'].split(chr(10))[0].split())[17:200]}\n     V85 {F[t][:110]} | 7B {m['c7']} Q3 {m['q3']} Q3first {m['q3first']} Q3.5 {m['q35']}")
        for k, c in top[:3]:
            if k != mine: print(f"     alt {k[:110]} | 7B {c['c7']} Q3 {c['q3']} Q3first {c['q3first']} Q3.5 {c['q35']}")
