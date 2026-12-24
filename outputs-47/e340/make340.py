"""E340, step 2: reading inputs. For every task whose programs return different results: at most 10 results (all results that take part in a comparison, then the most frequent ones) and at most 4 typical programs per result.
Sets: orig (train/dev, original short sentences), style (the same tasks, exact sentences), test (test descriptions as they are), tshort (exact test descriptions, read with their short sentence of E308; label = version 92's answer).
in340_bare.jsonl: header of the task + program; in340_ctx.jsonl: eight similar solved tasks + header + program (the text of step 8); in340_rm.jsonl: question + program for reward models. meta340.json: results, labels, counts. Written with Claude."""
import json, os, sys
from collections import Counter
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; os.environ["TAG"] = "_n92"; sys.argv = ["x"]; sys.path.insert(0, str(O / "v89nb")); from score89 import V, C, L
K = lambda s: V.K(json.loads(s)); META, BARE, CTX, RM = {}, [], [], []
def question(text, header):
    l = header.strip("\n").split("\n"); sig = next(x[12:] for x in l if x.startswith("# Function: ")); calls = [x[8:] for x in l if x.startswith("# Call: ")]
    return f"{text}\n\nImplement this Python function:\ndef {sig}:\n" + ("\nIt will be called like this:\n" + "\n".join(calls) + "\n" if calls else "")
for m in ("orig", "style", "test"):
    P = json.load(open(H / f"programs_{m}.json")); inpairs = {}
    for k, c in C[m].items(): inpairs.setdefault(k.split("|")[0], set()).update({K(c["new"]), K(c["old"])})
    for t, p in P.items():
        R = {}
        for key, src in p["results"].items():
            r = R.setdefault(K(key), {"key": key, "forms": Counter(), "src": {}})
            for n, f in src.items(): r["forms"].update(f); r["src"][n] = r["src"].get(n, 0) + sum(f.values())
        if len(R) < 2: continue
        need = inpairs.get(t, set()); order = sorted(R, key=lambda k: (k not in need, -sum(R[k]["forms"].values())))[:10]
        info = {"old": K(p["old"]) if p["old"] else None, "final": K(p["final"]) if p["final"] else None, "ref": V.K(L[m][t]["ref"]) if m != "test" else None, "own": p["own"], "results": order, "src": [R[k]["src"] for k in order], "count": [[n for _, n in R[k]["forms"].most_common(4)] for k in order]}
        progs = [[f for f, _ in R[k]["forms"].most_common(4)] for k in order]
        for s, q in ((m, p),) + ((("tshort", p["short"]),) if "short" in p else ()):
            META[f"{s}|{t}"] = info; ids = [f"{s}|{t}|{i}|{j}" for i, fs in enumerate(progs) for j in range(len(fs))]; flat = [f for fs in progs for f in fs]
            BARE.append({"group": f"{s}|{t}", "prefix": q["header"], "ids": ids, "programs": flat}); CTX.append({"group": f"{s}|{t}", "prefix": q["prefix"], "ids": ids, "programs": flat}); RM.append({"group": f"{s}|{t}", "question": question(q["text"], q["header"]), "ids": ids, "programs": flat})
json.dump(META, open(H / "meta340.json", "w"))
for name, D in (("bare", BARE), ("ctx", CTX), ("rm", RM)): (H / f"in340_{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in D))
for s in ("orig", "style", "test", "tshort"):
    G = [r for r in BARE if r["group"].startswith(s + "|")]; M = [META[r["group"]] for r in G]; ref = [(x["ref"] or x["final"]) for x in M]; print(f"{s}: {len(G)} tasks, {sum(len(r['ids']) for r in G)} programs; with right and wrong results: {sum(a in x['results'] and len(x['results']) > 1 for a, x in zip(ref, M))}; context chars {sum(len(r['prefix']) for r in CTX if r['group'].startswith(s + '|')) // len(G)}")
