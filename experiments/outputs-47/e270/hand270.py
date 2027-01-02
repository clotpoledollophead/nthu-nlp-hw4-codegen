"""E270: results worked out by hand as one more signal for each comparison pair. A model reads the description and the calls and writes "assert CALL == VALUE" without writing a program (prompt of V41/V50). Signal H of a pair =
mean over the calls on which the two results differ of: share of the hand-worked values equal to the other result minus share equal to V87's. As a direct vote this did not help before (V41, V50); here it is only one of
several independent signals. Usage: hand270.py OUT_PREFIX FILE.jsonl[,FILE.jsonl ...] [PAIR FILES] [VERSIONS] (rows: id = task, set|task or set|task|version with the calls listed in hand_in.jsonl; texts)
-> OUT_PREFIX_test.jsonl, OUT_PREFIX_lab.jsonl. VERSIONS: a = without rules, b = with the chosen rules (ask270.py), default both. Written with Claude."""
import ast, json, os, sys; OUTP = os.path.abspath(sys.argv[1]); FILES = [os.path.abspath(p) for p in sys.argv[2].split(",")]; PAIRF = [os.path.abspath(p) for p in sys.argv[3].split(",")] if len(sys.argv) > 3 and sys.argv[3] != "-" else None; VERS = sys.argv[4] if len(sys.argv) > 4 else "ab"; sys.argv = sys.argv[:1]; HA = os.path.dirname(os.path.abspath(__file__)); OA = os.path.dirname(HA); sys.path.insert(0, f"{OA}/e248"); os.chdir(f"{OA}/e248")
from eval248 import V
def plain(x):
    """The value in the submission's form: tuples as lists, sets as lists sorted by their JSON text."""
    if isinstance(x, (set, frozenset)): return sorted((plain(y) for y in x), key=lambda y: json.dumps(y, sort_keys=True))
    if isinstance(x, (list, tuple)): return [plain(y) for y in x]
    if isinstance(x, dict): return {(k if isinstance(k, str) else json.dumps(plain(k)) if isinstance(k, (tuple, frozenset)) else str(k)): plain(v) for k, v in x.items()}
    return x
BAD = object()
def values(text):
    """The values behind == of the assert lines, in order; BAD if a value is not a Python literal."""
    out = []
    for line in text.splitlines():
        line = line.strip().strip("`")
        if not line.startswith("assert "): continue
        try: out.append(plain(ast.literal_eval(ast.parse(line, mode="exec").body[0].test.comparators[0])))
        except Exception:
            try: out.append(plain(ast.literal_eval(line.rsplit("==", 1)[1].strip())))
            except Exception: out.append(BAD)
    return out
H_ = {}; n = [0, 0, 0, 0]; CALLS = {r["id"]: r["calls"] for r in map(json.loads, open(f"{HA}/hand_in.jsonl"))} if os.path.exists(f"{HA}/hand_in.jsonl") else {}
for f in FILES:
    for r in map(json.loads, open(f)):
        k = r["id"] if "|" in r["id"] else "test|" + r["id"]; idx = CALLS.get(k)
        if k.count("|") == 2:
            k, ver = k.rsplit("|", 1)
            if ver not in VERS: continue
        for x in r["texts"]:
            v = values(x); n[0] += 1; n[1] += len(v); n[2] += sum(y is BAD for y in v)
            if idx is None or len(idx) == len(v): H_.setdefault(k, []).append(dict(zip(idx or range(len(v)), v)))  # {number of the call: value}
            else: n[3] += 1
print(n[0], "answers,", n[1], "values,", n[2], "unreadable,", n[3], "answers with another number of lines (left out)")
P = {}
for f in PAIRF or [f"{OA}/e242/{f}.jsonl.pairs.json" for f in ("test_rw", "test_all", "lab", "lab2")]: P.update(json.load(open(f)))
def close(a, b):
    """Equal values; numbers with a relative difference of up to 1e-6 (hand-worked decimals are often rounded)."""
    if isinstance(a, bool) or isinstance(b, bool): return a is b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        try: return a == b or abs(a - b) <= 1e-6 * max(1.0, abs(b))
        except OverflowError: return False
    if isinstance(a, list) and isinstance(b, list): return len(a) == len(b) and all(map(close, a, b))
    if isinstance(a, dict) and isinstance(b, dict): return a.keys() == b.keys() and all(close(a[k], b[k]) for k in a)
    return type(a) is type(b) and a == b
same = lambda v, x: v is not BAD and close(v, x); c = {"test": 0, "lab": 0}
with open(OUTP + "_test.jsonl", "w") as ft, open(OUTP + "_lab.jsonl", "w") as fl:
    for k, p in P.items():
        w, t = k.split("|")[:2]; d = [i for i, (a, b) in enumerate(zip(p["v87"], p["other"])) if not close(a, b)]; z = []
        for v in H_.get(f"{w}|{t}", []):
            e = [i for i in d if i in v]
            if e: z.append(sum(same(v[i], p["other"][i]) - same(v[i], p["v87"][i]) for i in e) / len(e))
        if not z: continue
        z = sum(z) / len(z); c["test" if w == "test" else "lab"] += 1
        (ft if w == "test" else fl).write(json.dumps({"id": f"{k}|vo", "p": [{"a": (1 + z) / 2, "b": (1 - z) / 2, "both": 0, "neither": 0}]}) + "\n")
print("pairs with a hand-worked signal:", c)
