"""For reading: every test task whose answer differs between two CSV files, with the support for both answers in each kind of evidence of V88 (stored results only). Usage: read88.py NEW.csv [OLD.csv].
Written with Claude."""
import csv, json, os, re, sys
A = [os.path.abspath(p) for p in sys.argv[1:]]; sys.argv = sys.argv[:1]; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../e241")); sys.path[:0] = [os.getcwd(), "../e235", "../v87nb"]
from eval241 import *
import compare_base87_lib as L
old, new = L.read(A[1] if len(A) > 1 else O / "submission-v87.csv"), L.read(A[0]); TR = {r["task_id"]: r for r in map(json.loads, open("../../data/test.jsonl"))}; TQ = json.load(open(O / "e214/tb.jsonl.options.json")); D = {}
for m, f in (("plain7b", HX / "outs_imp_test_7b.json"), ("plainseed", HX / "outs_imp_test_seed.json"), ("plainq3", HX / "outs_imp_test_q3.json"), ("plainq35", HX / "outs_imp_test_q35.json"), ("plainbase", HX / "outs_imp_test_seedbase.json")):
    if f.exists(): D[m] = json.load(open(f))
LT = {}
for m in ("q35", "q3", "7b"):
    for r in map(json.loads, open(O / f"e231/MS_test_{m}.jsonl")):
        t = r["id"].split("|")[3]; o = r["order"]; ok = {c: v for c, v in r["p"].items() if "ABCDEF".index(c) < len(o)}; s = sum(ok.values()) or 1; d = LT.setdefault((t, m), Counter()); [d.update({V.K(TQ[t]["options"][o["ABCDEF".index(c)]]): v / s / 8}) for c, v in ok.items()]
cut = lambda x, n=190: x if len(x) <= n else x[:n - 3] + "..."; js = lambda x: json.dumps(x, ensure_ascii=False)
def sup(t, a):
    k = V.K(a); m = V.TEST[t]; s = lambda L_, n: f"{sum(V.K(o) == k for o in L_ if o)}/{n}"; return " ".join([f"7B {s(m['c7'], 40)}", f"q3 {s(m['q3'], 4)}", f"first {s(m['q3first'], 4)}", f"q35 {s(m['q35'], 4)}"] + [f"{n} {s(d[t], 40)}" for n, d in D.items()] + ["letters " + " ".join(f"{LT[t, x][k]:.2f}" for x in ("q35", "q3", "7b") if (t, x) in LT)])
ch = [t for t in old if not L.same(old[t], new[t])]
for t in sorted(ch, key=lambda t: int(t[5:])):
    r = TR[t]; inp = r["inputs"]; d = [i for i, (a, b) in enumerate(zip(old[t], new[t])) if not L.same(a, b)]
    print(f"--- {t[5:]}{' *' if t in E.KNOWN else ''}: {' '.join(r['prompt'].split(chr(10) + chr(10) + 'Implement')[0].split())} | {r['prompt'].split('def ')[-1].split(':')[0].strip()[:90]}")
    for i in d[:2]: print(f"   {cut(str(inp[i]), 170)}\n      old {cut(js(old[t][i]))}\n      new {cut(js(new[t][i]))}")
    print(f"   old: {sup(t, old[t])}\n   new: {sup(t, new[t])}")
print(len(ch), "tasks differ")
