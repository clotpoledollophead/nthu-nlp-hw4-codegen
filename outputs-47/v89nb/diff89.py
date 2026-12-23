"""Which test answers differ between two versions of the comparisons? diff89.py TAG_A "KINDS A" TAG_B "KINDS B" [ODDS]; for the 24 affected tasks and the reading list it says which one fits (coverage only, never used to change a single
answer). Written with Claude."""
import os, sys, json, math, subprocess; a = sys.argv[1:]
if "--dump" in a:
    os.environ["TAG"] = a[0]; sys.argv = ["x"]; from score89 import *
    A, best = answers("test", a[1].split(), None, math.log(float(a[2]))); print("@@" + json.dumps({t: V.K(o) for t, o in A.items()})); raise SystemExit
import csv; HS = os.path.dirname(os.path.abspath(__file__)); lim = a[4] if len(a) > 4 else "3"
def dump(tag, kinds): out = subprocess.run([sys.executable, "-W", "ignore", __file__, tag, kinds, lim, "--dump"], capture_output=True, text=True, cwd=HS); assert out.returncode == 0, out.stderr[-800:]; return json.loads(out.stdout.split("@@")[1])
A, B = dump(a[0], a[1]), dump(a[2], a[3]); sys.argv = ["x"]; from score89 import KN, READ, OK, V, old
T = {r["task_id"]: r for r in map(json.loads, open(f"{HS}/../../data/test.jsonl"))}; own = json.load(open(f"{HS}/own89.json")); n = 0
def fits(t, k): return ("fits" if k == V.K(V.V85[t]) else "does not fit") if t in KN else ("fits" if k in OK[t] else "does not fit") if t in READ else "not judged"
for t in sorted(set(A) | set(B), key=lambda t: int(t[5:])):
    x, y = A.get(t, V.K(old[t])), B.get(t, V.K(old[t]))
    if x != y: n += 1; print(f"\n{t[5:]} ({'short' if own[t] else 'exact'}) {T[t]['prompt'].split('Implement this')[0].strip()} | {T[t]['prompt'].split('def ')[-1].strip()}\n   in {str(T[t]['inputs'])[:200]}\n   A {'(V87) ' if t not in A else ''}{x[:230]} | {fits(t, x)}\n   B {'(V87) ' if t not in B else ''}{y[:230]} | {fits(t, y)}")
print(f"\n{len(A)} and {len(B)} answers replaced; {n} differ")
