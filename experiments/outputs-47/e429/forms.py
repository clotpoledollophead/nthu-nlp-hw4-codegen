"""Programs of the prompt forms that show solved tasks (E426, E430), in the shape that var93.py reads: {"MODE|TASK": [[programs of one form], ...]}. Several answer files of the same form and task are joined (the five fixed sets of E430).
Usage: forms.py OUT KIND:RAW [KIND:RAW ...]   KIND def = continuation after "def name(...):", page = continuation that begins with the program. Generative AI usage: written with help from Claude."""
import json, os, sys
OUT, *SPEC = sys.argv[1:]; OUT = os.path.abspath(OUT); SPEC = [(a.split(":", 1)[0], os.path.abspath(a.split(":", 1)[1])) for a in SPEC]; sys.argv = ["x"]; H = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(H); os.environ.setdefault("TAG", "_v101"); sys.path.insert(0, f"{O}/v89nb")
sys.path[:0] = [f"{O}/{x}" for x in ("e241", "e213", "e221", "e216")]; os.chdir(f"{O}/e244"); from common213 import ROW, g; from imports241 import add_imports
sig = lambda t: ROW[t]["prompt"].split("def ")[-1].split("\n")[0].strip().rstrip(":").strip(); D = {}
for n, (kind, raw) in enumerate(SPEC):
    for r in map(json.loads, open(raw)):
        i = "|".join(r["id"].split("|")[-2:]); t = i.split("|")[1]; forms = D.setdefault(i, [[] for _ in SPEC])
        forms[n] += [add_imports(x.split("\n```")[0].strip("\n") if kind == "page" else f"def {sig(t)}:\n" + x.split("\n```")[0].rstrip()) for x in r["texts"]]
assert all(all(f) for f in D.values()), "a form is missing for a task"; json.dump(D, open(OUT, "w")); print(OUT, len(D), "tasks,", len(SPEC), "forms,", sum(len(f) for x in D.values() for f in x), "programs")
