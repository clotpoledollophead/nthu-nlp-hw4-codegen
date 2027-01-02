"""E213: how many samples give V85's answer (V85's answers are not gold labels) for prompts P|task, next to the plain prompt; prints the clearer descriptions C|task.
Usage: eval1.py ANSWERS.jsonl [show]. Written with Claude."""
import csv, sys
from collections import Counter
from common213 import *
csv.field_size_limit(10**9); F = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(O / "submission-v85.csv"))}
num = lambda v: float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else [num(x) for x in v] if isinstance(v, list) else {k: num(x) for k, x in v.items()} if isinstance(v, dict) else v
K = lambda o: json.dumps(num(o), sort_keys=True)
def outs(t, texts, row=None): return list(g["sandbox_pool"].map(lambda s: g["collect_outputs"](row or ROW[t], g["clean_code"](s, row or ROW[t])), texts))
if __name__ == "__main__":
    A = [json.loads(l) for l in open(sys.argv[1])]; right = 0; P = [r for r in A if r["id"].startswith("P|")]
    for r in P:
        t = r["id"].split("|")[1]; o = outs(t, r["texts"]); n = sum(bool(x) and K(x) == K(F[t]) for x in o); right += n > len(o) / 2; c = Counter(K(x) for x in o if x and K(x) != K(F[t])).most_common(1)
        print(f"{t[5:]:>4} V85's answer {n}/{len(o)} cut {sum(r['cut'])} | other: {c[0][1] if c else 0}x {c[0][0][:110] if c else ''}")
    if P: print("majority gives V85's answer on", right, "of", len(P))
    if "show" in sys.argv:
        for r in A:
            if r["id"].startswith("C|"):
                print("\n##", r["id"], "|", ROW[r["id"].split("|")[1]]["prompt"].split("\n")[0][17:]); [print("   -", " ".join(x.split())[:700]) for x in r["texts"]]
