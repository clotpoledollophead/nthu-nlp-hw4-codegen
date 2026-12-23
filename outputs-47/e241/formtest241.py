"""For reading: test tasks whose answer is not just numbers/booleans and where the favourite of the 7B's plain completions (with imports added) has at least MIN of the samples and differs from V87's answer.
Usage: formtest241.py [MIN]. Written with Claude."""
import sys; MIN = float(sys.argv[1]) if len(sys.argv) > 1 else 0.5; sys.argv = [sys.argv[0]]
from form241 import *
sys.path.insert(0, "../v87nb"); import compare_base87_lib as L
if __name__ == "__main__":
    old = L.read(O / "submission-v87.csv"); P_ = json.load(open(HX / "outs_imp_test_7b.json")); TR = {r["task_id"]: r for r in map(json.loads, open("../../data/test.jsonl"))}; n = Counter(); cut = lambda x, m=150: x if len(x) <= m else x[:m - 3] + "..."
    for t in sorted(old, key=lambda t: int(t[5:])):
        b, p = favourite(P_[t]); a = old[t]
        if b is None or V.K(a) == V.K(b): continue
        nm = num(a); n["number" if nm else "other", p >= MIN] += 1
        if nm or p < MIN: continue
        m = V.TEST[t]; k = V.K(a); r8 = sum(V.K(o) == k for o in m["q3first"] + m["q35"] if o); d = next(i for i, (x, y) in enumerate(zip(a, b)) if not L.same(x, y)) if any(not L.same(x, y) for x, y in zip(a, b)) else 0
        print(f"--- {t[5:]}{'*' if t in E.KNOWN else ''} {kind(a, b)} plain {p:.2f} | V87's answer: 7B {sum(V.K(o) == k for o in m['c7'] if o)}/40, reasoning {r8}/8 | {' '.join(TR[t]['prompt'].split(chr(10) + chr(10) + 'Implement')[0].split())}\n     {cut(str(TR[t]['inputs'][d]), 120)} | V87 {cut(json.dumps(a[d], ensure_ascii=False), 120)} | plain {cut(json.dumps(b[d], ensure_ascii=False), 120)}")
    print("differences from V87 (kind of answer, share >= MIN):", dict(n))
