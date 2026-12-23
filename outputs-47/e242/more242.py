"""E242b: every other result with some support as a challenger of V87's answer on the disputed test tasks: at least one of the 12 reasoning programs (Qwen3-8B before / after self-repair, Qwen3.5-9B) or at least LOW
of the 7B's normal programs or plain completions; pairs that test.jsonl already asks are left out. The same question as prep242.py. Usage: more242.py OUT.jsonl SAMPLES THINK LOW [count]. Written with Claude."""
import os, sys; ARG9 = sys.argv[1:]; sys.argv = sys.argv[:1] + ["test", "x", "1", "1"]; H9 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H9)
from prep242 import *
import compare_base87_lib as L
if __name__ == "__main__":
    out, n, think, low = os.path.join(H9, ARG9[0]), int(ARG9[1]), int(ARG9[2]), float(ARG9[3]); old = L.read(O / "submission-v87.csv"); PL = json.load(open(HX / "outs_imp_test_7b.json")); seen = {}; Q, pairs = [], {}
    for k, p in json.load(open(os.path.join(H9, "test.jsonl.pairs.json"))).items(): seen.setdefault(k.split("|")[1], set()).add(V.K(p["other"]))
    for t, a in old.items():
        if a is None: continue
        m = V.TEST[t]; R = {}
        for name, X, need in (("7B", m["c7"], low), ("plain", PL[t], low), ("q3", m["q3"], 0), ("q3first", m["q3first"], 0), ("q35", m["q35"], 0)):
            for o in X:
                if o and not V.none(o) and len(o) == len(a) and V.K(o) != V.K(a): r = R.setdefault(V.K(o), {"outputs": o, "from": Counter()}); r["from"][name] += 1 / len(X)
        keep = [(k, r) for k, r in R.items() if any(r["from"][x] > 0 for x in ("q3", "q3first", "q35")) or max(r["from"]["7B"], r["from"]["plain"]) >= low]; keep = [(k, r) for k, r in keep if k not in seen.get(t, ())]; keep.sort(key=lambda x: -sum(x[1]["from"].values()))
        for i, (k, r) in enumerate(keep[:5], len(seen.get(t, ()))):
            b = r["outputs"]; pairs[f"test|{t}|{i}"] = {"from": {x: round(v, 3) for x, v in r["from"].items() if v}, "plain share": round(r["from"]["plain"], 3), "v87": a, "other": b, "number": num(a), "differs": kind(a, b)}
            for order in ("vo", "ov"): Q.append({"id": f"test|{t}|{i}|{order}", "messages": [{"role": "user", "content": question(Q3.ROWS["test"][t] if "test" in Q3.ROWS else E.ROW[t], *((a, b) if order == "vo" else (b, a)))}], "n": n, "think": think})
    good = [t[5:] for t in E.KNOWN if any(V.K(p["other"]) == V.K(V.V85[t]) for k, p in pairs.items() if k.split("|")[1] == t)]
    print(len(pairs), "pairs on", len({k.split('|')[1] for k in pairs}), "tasks,", len(Q) * n, "samples per model | numbers", sum(p["number"] for p in pairs.values()), "| (check only) affected tasks whose V85 answer is among the new challengers:", " ".join(good))
    if ARG9[4:] != ["count"]: open(out, "w").write("".join(json.dumps(q) + "\n" for q in Q)); json.dump(pairs, open(out + ".pairs.json", "w")); print(Q[0]["messages"][0]["content"][:900])
