"""Blind reading of changed test answers: for every task whose answer a rule changes, the description and up to three calls with both answers in random order (1 / 2), without saying which one is V87's and which
tasks belong to the 24 affected ones. The key goes to a separate file. After reading, NAME.verdict.json = {"task": "1" | "2" | "0"} (0 = the description does not decide) is joined with the key.
Usage: blind.py CHANGES.json NAME          CHANGES = {rule: {task: outputs}} or {task: outputs}
       blind.py join NAME                  counts better / worse / undecided per rule. Written with Claude."""
import csv, json, random, sys
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; csv.field_size_limit(10**9); js = lambda v: (lambda s: s if len(s) <= 230 else s[:150] + " ... " + s[-60:])(json.dumps(v, ensure_ascii=False))
if sys.argv[1] == "join":
    N = sys.argv[2]; K, VD = json.load(open(f"{N}.key.json")), json.load(open(f"{N}.verdict.json")); miss = [t for t in K["new"] if t not in VD]; print("without a verdict:", miss) if miss else None; KN = "106 143 651 709 951 490 906 374 26 104 534 391 857 411 387 243 652 218 899 838 907 128 241 452".split()
    for r, T in K["rules"].items():
        b = [t for t in T if VD.get(t) == K["new"][t]]; w = [t for t in T if VD.get(t) in ("1", "2") and VD[t] != K["new"][t]]; u = [t for t in T if VD.get(t) == "0"]; print(f"{r}: {len(T)} changes | clearly better {len(b)}: {' '.join(b)} | clearly worse {len(w)}: {' '.join(w)} | undecided {len(u)}: {' '.join(u)} |", "PASSES (2)" if len(b) >= len(w) + 4 and len(b) >= 3 * len(w) else "does not pass (2)", "| affected tasks among them:", " ".join(t for t in T if t in KN))
    raise SystemExit
C = json.load(open(sys.argv[1])); N = sys.argv[2]; C = C if all(isinstance(v, dict) for v in C.values()) else {"all": C}; old = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(O / "submission-v87.csv"))}; ROW = {r["task_id"]: r for r in map(json.loads, open(O.parent / "data/test.jsonl"))}
A = {}; [A.setdefault(t, []).append(o) for d in C.values() for t, o in d.items() if json.dumps(o) not in map(json.dumps, A.get(t, []))]; rnd = random.Random(20261223); key, out = {"new": {}, "rules": {r: [t[5:] for t in d] for r, d in C.items()}}, []
for t in sorted(A, key=lambda t: rnd.random()):
    for i, o in enumerate(A[t]):
        first = rnd.random() < 0.5; a, b = (o, old[t]) if first else (old[t], o); key["new"][t[5:]] = "1" if first else "2"; d = [j for j, (x, y) in enumerate(zip(a, b)) if json.dumps(x) != json.dumps(y)][:3]; r = ROW[t]
        out.append(f"--- {t[5:]}{' (second pair)' if i else ''}: {' '.join(r['prompt'].split(chr(10) * 2 + 'Implement')[0].split())} | {r['prompt'].split('def ')[-1].split(':')[0].strip()[:90]}\n" + "\n".join(f"   {str(r['inputs'][j]).strip()[:200]}\n      1: {js(a[j])}\n      2: {js(b[j])}" for j in d))
Path(f"{N}.txt").write_text("\n".join(out) + "\n"); json.dump(key, open(f"{N}.key.json", "w")); print(len(A), "tasks to read in", f"{N}.txt")
