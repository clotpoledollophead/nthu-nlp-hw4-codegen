"""E399, reading only: the judge's texts about one comparison (from the dumped prompts and answers). Usage: read399.py MODE TASK [CHARS]. For the practice set and the labelled tasks only the comparisons whose other result is right. Written with Claude."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(H); m, t = sys.argv[1], f"MBPP/{sys.argv[2]}"; n = int(sys.argv[3]) if len(sys.argv) > 3 else 900
C = json.load(open(f"{O}/v89nb/cache/comp_{m}_dj.json"))
for kind in ("with_rules", "without_rules"):
    for l in open(f"{O}/v89nb/cache/dump_{kind}_{m}_dj.jsonl"):
        r = json.loads(l); k, order = r["key"].rsplit("|", 1)
        if not k.startswith(t + "|"): continue
        c = C[k]; print(f"===== {k} {order} J={c['with'] if c['with'] is not None else c['without']:+.2f} new={c['new'][:80]} old={c['old'][:80]}"); q = r["messages"][-1]["content"] if "messages" in r else ""
        if order == "old first": print(q[:q.find("Compare both results")][:1500])
        for x, p in zip(r["texts"], r["p"]): print("--- answer (P:", {a: round(b, 2) for a, b in p.items()}, ")"); print(x[-n:])
