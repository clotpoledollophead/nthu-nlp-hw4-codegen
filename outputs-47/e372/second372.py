"""E372: the alternative rules for short descriptions (E369: a plain sum of the evidence instead of "every kind agrees") as SECOND final file. They did not pass the check for the main file, but the better of the two chosen files counts on the private part, so a second file with the same expected quality and other answers is worth something.
Writes one file per rule: the main file, only the disputed short descriptions decided by the other rule. Usage: second372.py MAIN.csv SHORT2_TAG ORIG_TAG TEST_TAG [more forms of e369/choose369.py]. No task numbers, no leaderboard scores. Written with Claude."""
import csv, io, json, contextlib, os, sys; HERE_ = os.path.dirname(os.path.abspath(__file__)); MAIN = os.path.abspath(sys.argv[1]); sys.argv = ["choose369.py", *sys.argv[2:]]; csv.field_size_limit(10 ** 9)
src = open(f"{HERE_}/../e369/choose369.py").read().replace("os.path.abspath(__file__)", repr(f"{HERE_}/../e369/choose369.py")).split('\nprint("now:"')[0]
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, "choose369", "exec"), globals())
rows_ = list(csv.DictReader(open(MAIN))); main = {r["task_id"]: json.loads(r["outputs"]) for r in rows_}; before = {k.split("|")[0]: json.loads(c["old"]) for k, c in D["test"].items()}
now_ = changes("test", NOW); diff = [t for t in before if V.K(main[t]) != V.K(json.loads(now_[t]["new"]) if t in now_ else before[t])]; print("short descriptions in which the main file differs from the present rule on this evidence:", diff)
RULES = {"JPEPT10": (("P",), ("J", "EP", "T"), 10, False), "JPEPT6": (("P",), ("J", "EP", "T"), 6, False), "JPEP6": (("P",), ("J", "EP"), 6, False), "JPT6": (("P",), ("J", "T"), 6, False), "JP6": (("P",), ("J",), 6, False), "JPEPT3": (("P",), ("J", "EP", "T"), 3, False)}
for name_, cand in RULES.items():
    ch = changes("test", cand); new = {t: json.loads(ch[t]["new"]) if t in ch else before[t] for t in before}; other = {t: v for t, v in new.items() if V.K(v) != V.K(main[t])}
    for kind, X_ in (("", other), ("_plus", {t: v for t, v in other.items() if t in ch})):  # _plus: the main file's own changes stay, only new ones are added
        p = f"{HERE_}/second_{name_}{kind}.csv"
        with open(p, "w", newline="") as f: z = csv.DictWriter(f, fieldnames=rows_[0].keys()); z.writeheader(); z.writerows({**r, "outputs": json.dumps(X_[r["task_id"]])} if r["task_id"] in X_ else r for r in rows_)
        print(f"{name_ + kind:14} {len(X_)} other answers ({sum(t in ch for t in X_)} new changes, {sum(t not in ch for t in X_)} taken back) |", show(CAND.index(cand))[:150])
