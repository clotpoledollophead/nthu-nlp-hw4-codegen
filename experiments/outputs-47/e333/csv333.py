"""E333 -> a CSV: runs e369/choose369.py (evidence of version 95, MEAN=1) with further kinds of evidence, takes the rule that it chooses and writes the submission in which the short descriptions are decided by this rule. Everything else is version 95. First it checks that the present rule gives version 95 for every disputed short description.
Usage: csv333.py OUT.csv TAG KIND [KIND ...]   (TAG: joined comparisons of all three sets; KIND: ER, ES, ...). Written with Claude."""
import contextlib, csv, glob, io, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(H); OUT = os.path.abspath(sys.argv[1]); TAG = sys.argv[2]; KINDS = sys.argv[3:]; C = f"{O}/e369/choose369.py"
sys.argv = [C, TAG, TAG, TAG, "header", "page", "recite", "middle", "cpp", *KINDS]; os.environ["MEAN"] = "1"; g = {"__file__": C, "__name__": "x"}; buf = io.StringIO()
with contextlib.redirect_stdout(buf): exec(compile(open(C).read(), C, "exec"), g)
csv.field_size_limit(10 ** 9); K = lambda text: g["V"].K(json.loads(text)); rows = list(csv.DictReader(open(f"{O}/submission-v95.csv", encoding="utf-8-sig"))); now = {r["task_id"]: r["outputs"] for r in rows}
rule, present = g["CAND"][g["i"]], g["NOW"]; a, b = g["changes"]("test", rule), g["changes"]("test", present); old = {k.split("|")[0]: c["old"] for k, c in g["D"]["test"].items()}
wrong = [t for t in old if K(now[t]) != (K(b[t]["new"]) if t in b else K(old[t]))]; print("present rule gives version 95:", len(old) - len(wrong), "of", len(old), "disputed short tasks", wrong[:8])
print("chosen rule:", "+".join(rule[0]), "|", " ".join(rule[1]), "|", f"{rule[2]}:1", "| every kind agrees" if rule[3] else "| sum only"); files = sorted(glob.glob(f"{O}/submission-v*.csv")); new = dict(now); note = []
for t in sorted(old, key=lambda t: int(t[5:])):
    want = K(a[t]["new"]) if t in a else K(old[t])
    if want == K(now[t]): continue
    if t in a: new[t] = a[t]["outputs"] if isinstance(a[t]["outputs"], str) else json.dumps(a[t]["outputs"])
    else: new[t] = next(r["outputs"] for f in files for r in csv.DictReader(open(f, encoding="utf-8-sig")) if r["task_id"] == t and K(r["outputs"]) == want)
    assert K(new[t]) == want, t; note.append(t[5:] + ("" if t in a else " (back to step 6)"))
if wrong: raise SystemExit("stopped: the present rule does not give version 95")
with open(OUT, "w", newline="") as f: w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows({**r, "outputs": new[r["task_id"]]} for r in rows)
print(len(note), "answers differ from version 95:", ", ".join(note) or "none", "->", os.path.basename(OUT)); sys.path.insert(0, O)
