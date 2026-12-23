"""E242c, second part: every other result as a challenger of V87's answer on the test tasks with rewritten descriptions (the 7B's grouping of E247): at least one reasoning program or at least LOW of the 7B's normal
programs or plain completions; pairs of test_rw.jsonl are left out (already answered). The question is the one of prep242.py. Usage: all242.py OUT.jsonl LOW MOST. Written with Claude."""
import os, sys; ARG8 = sys.argv[1:]; sys.argv = sys.argv[:1] + ["test", "x", "1", "1"]; H9 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H9)
from prep242 import *
import compare_base87_lib as L
if __name__ == "__main__":
    out, low, most = os.path.join(H9, ARG8[0]), float(ARG8[1]), int(ARG8[2]); old = L.read(O / "submission-v87.csv"); PL = json.load(open(HX / "outs_imp_test_7b.json")); seen = {}; Q, pairs = [], {}; lm = json.load(open(O / "e247/split247lm.json"))
    for k, p in json.load(open(os.path.join(H9, "test_rw.jsonl.pairs.json"))).items(): seen.setdefault(k.split("|")[1], set()).add(V.K(p["other"]))
    for t, a in old.items():
        if a is None or lm["test"][t] >= lm["cut"]: continue
        m = V.TEST[t]; R = {}
        for name, X in (("7B", m["c7"]), ("plain", PL[t]), ("q3", m["q3"]), ("q3first", m["q3first"]), ("q35", m["q35"])):
            for o in X:
                if o and not V.none(o) and len(o) == len(a) and V.K(o) != V.K(a): r = R.setdefault(V.K(o), {"outputs": o, "from": Counter()}); r["from"][name] += 1 / len(X)
        keep = [(k, r) for k, r in R.items() if k not in seen.get(t, ()) and (any(r["from"][x] > 0 for x in ("q3", "q3first", "q35")) or max(r["from"]["7B"], r["from"]["plain"]) >= low)]; keep.sort(key=lambda x: -sum(x[1]["from"].values()))
        for i, (k, r) in enumerate(keep[:most]):
            b = r["outputs"]; pairs[f"test|{t}|n{i}"] = {"from": {x: round(v, 3) for x, v in r["from"].items() if v}, "plain share": round(r["from"]["plain"], 3), "v87": a, "other": b, "number": num(a), "differs": kind(a, b)}
            for order in ("vo", "ov"): Q.append({"id": f"test|{t}|n{i}|{order}", "messages": [{"role": "user", "content": question(Q3.ROWS["test"][t] if "test" in Q3.ROWS else E.ROW[t], *((a, b) if order == "vo" else (b, a)))}]})
    open(out, "w").write("".join(json.dumps(q) + "\n" for q in Q)); json.dump(pairs, open(out + ".pairs.json", "w")); print(len(pairs), "new pairs on", len({k.split('|')[1] for k in pairs}), "tasks,", len(Q), "questions, longest", max(len(q["messages"][0]["content"]) for q in Q), "characters")
