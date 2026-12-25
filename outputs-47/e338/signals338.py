"""Adds the signals of later experiments to the collected comparisons, matched by task and result: prec = the judge with precedents (E338, field "shots" of comp_MODE{PREC}.json), ps = plain completions of Coder-7B with the larger pool of solved tasks (E337,
e337/out337.jsonl: share of the other result minus share of the answer of step 6), named = the same with precedents named by the judge itself (E343), jstate = classifier on the judge's internal states (E342), jm = the comparison's verdict averaged over five points of the same answers (E336, comp_MODE{JM}.json), au_room / au_code (E333, comp_MODE{AU}.json).
Usage: signals338.py MODE BASE_TAG OUT_TAG [prec=TAG] [named=TAG] [jstate=TAG] [ps=FILE] [jm=TAG] [au=TAG]. Written with Claude."""
import json, os, re, sys
from pathlib import Path
MODE, BASE, OUT = sys.argv[1:4]; ARG = dict(a.split("=") for a in sys.argv[4:]); H = Path(__file__).resolve().parent; O = H.parent; C = O / "v89nb/cache"; comp = json.load(open(C / f"comp_{MODE}{BASE}.json")); n = {}
sys.argv = ["x"]; os.environ.setdefault("TAG", "_n92"); sys.path.insert(0, str(O / "v89nb")); from score89 import V
name = lambda k, c: (k.split("|")[0], c["new"], c["old"])
def take(tag, get, field):
    other = {name(k, c): get(c) for k, c in json.load(open(C / f"comp_{MODE}{tag}.json")).items()}; n[field] = 0
    for k, c in comp.items():
        v = other.get(name(k, c))
        if v is not None: c[field] = v; n[field] += 1
if "prec" in ARG: take(ARG["prec"], lambda c: c.get("shots"), "prec")
if "named" in ARG: take(ARG["named"], lambda c: c.get("shots"), "named")
if "jstate" in ARG: take(ARG["jstate"], lambda c: c.get("jstate"), "jstate")
if "jm" in ARG: take(ARG["jm"], lambda c: (c["with"] if c["with"] is not None else c["without"]) if c["own"] else (lambda v: sum(v) / len(v))([x for x in (c["with"], c["without"]) if x is not None]), "jm")
if "au" in ARG: take(ARG["au"], lambda c: c.get("au_room"), "au_room"); take(ARG["au"], lambda c: c.get("au_code"), "au_code")
if "inputs" in ARG: take(ARG["inputs"], lambda c: c.get("inputs35"), "inputs35"); take(ARG["inputs"], lambda c: c.get("inputs7"), "inputs7")  # E379 (a)
if "tp" in ARG: take(ARG["tp"], lambda c: c.get("tp"), "tp")  # E354
if "ps" in ARG:
    cwd = os.getcwd(); sys.path[:0] = [str(O / x) for x in ("e241", "e213", "e221", "e216")]; os.chdir(O / "e244"); from common213 import ROW, g; from imports241 import add_imports; os.chdir(cwd); D = {}
    for r in map(json.loads, open(O / ARG["ps"])):
        s, t = r["id"].split("|")[-2:]
        if s == MODE and any(k.split("|")[0] == t for k in comp): D[t] = [add_imports(re.split(r"\n(?:# (?:Task|Function|Call):|```)", x)[0].strip("\n")) for x in r["texts"]]
    jobs = sorted({(t, c) for t, L_ in D.items() for c in L_}); outs = dict(zip(jobs, g["sandbox_pool"].map(lambda j: g["collect_outputs"](ROW[j[0]], j[1]), jobs))); n["ps"] = 0
    def key(o):
        try: return V.K(o) if o and not V.none(o) else None
        except OverflowError: return None
    K = {j: key(o) for j, o in outs.items()}
    for k, c in comp.items():
        t = k.split("|")[0]
        if t in D: a, b = V.K(json.loads(c["new"])), V.K(json.loads(c["old"])); r = [K[t, x] for x in D[t]]; c["ps"] = (r.count(a) - r.count(b)) / len(r); n["ps"] += 1
f = C / f"comp_{MODE}{OUT}.json"; f.with_suffix(".new").write_text(json.dumps(comp)); os.replace(f.with_suffix(".new"), f); (C / f"duels_{MODE}{OUT}.json").write_text("{}"); print(MODE, OUT, len(comp), "comparisons; added:", n)
