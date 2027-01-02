"""E298 (the user's idea: one of the three models rewords the descriptions, the old rules are only prompts): like E271, but with the rules that step 9 of version 89 chose from the difference between two results (44 rules, at most
two per comparison), and for all tasks whose programs disagree, also the short descriptions (most of the remaining errors are there). Qwen3.5-9B writes the description again so that it says in plain words what the chosen rules mean
for it, everything else stays; then Coder-7B writes 40 programs with its usual prompt (4 rewordings x 10). A rewording that loses a number or a quoted text of the description is not used (general check of the form).
The programs are used as a further witness (share with the other result minus share with step 6's) and as a source of new results, never as votes. The same text for every description.
Usage: make298.py ask -> reword_in.jsonl;   make298.py solve ANSWERS.jsonl OUT.jsonl. Written with Claude."""
import json, re, sys; ARG = sys.argv[1:]; sys.argv = ["x"]; sys.path[:0] = ["../e213", "../e221"]
from common213 import *
from collections import Counter, defaultdict
H = Path(__file__).resolve().parent; C = {m: json.load(open(O / f"v89nb/cache/comp_{m}_v.json")) for m in ("test", "orig", "style")}; ROWS = {"test": ROW, "orig": ROW, "style": VAL}
SHOW = re.search(r'SHOW = """(.*?)"""', (O / "e271/reword271.py").read_text(), re.S)[1]; exec((O / "v89nb/rules89.txt").read_text())
USED = defaultdict(set)
for k, c in C["test"].items():
    for i in c["chosen"]: USED[i].add(k.split("|")[0])
KEEP = {i for i in range(len(RULES)) if len(USED[i]) >= 3}  # E316: no rule that serves only one or two test tasks
NAMES = [n for n, _, _ in RULES]; exec((O / "v89nb/rules90.txt").read_text()); CLEAN = {n: (r, x) for n, r, x in RULES}; assert set(CLEAN) == {NAMES[i] for i in KEEP}
def text_of(row): return " ".join(row["prompt"].split("\n\nImplement")[0].split())
def signature(row): return row["prompt"].split("def ")[-1].split("\n")[0].strip().rstrip(":")
def cut(x, n=160): return x if len(x) <= n else x[:n] + "..."
def exact(text):
    m = re.findall(r"(?im)^\W*Exact\W*:\W*(Write a.+?)\s*$", text); d = re.sub(r'[*`]+$', "", m[-1]).strip() if m else None; return d if d and 5 <= len(d.split()) <= 110 else None
def keeps(d, old): return all(x in d for x in re.findall(r"\d+(?:\.\d+)?|'[^' ][^']*'|\"[^\"]+\"", old))
def with_description(row, d): return dict(row, prompt=d + "\n\nImplement" + row["prompt"].partition("\n\nImplement")[2])
if ARG[0] == "ask":
    rows = []
    for m in C:
        n = defaultdict(Counter)
        for k, c in C[m].items(): n[k.split("|")[0]].update(c["chosen"])
        for t in sorted(n, key=lambda t: int(t[5:])):
            ids = [i for i, _ in n[t].most_common() if i in KEEP][:3]; row = ROWS[m][t]
            if not ids: continue
            calls = "; ".join(cut(row["entry_point"] + re.sub(r",\s*\)$", ")", s.strip())) for s in row["inputs"][:3])
            rows.append({"id": f"{m}|{t}", "n": 4, "messages": [{"role": "user", "content": SHOW.format(d=text_of(row), f=signature(row), c=calls, rules="\n".join("Rule: {} Example: {}".format(*CLEAN[NAMES[i]]) for i in ids))}]})
    (H / "reword_in.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows)); print(len(rows), "descriptions:", dict(Counter(r["id"].split("|")[0] for r in rows))); print(rows[3]["messages"][0]["content"])
if ARG[0] == "solve":
    rows, n = [], Counter()
    for r in map(json.loads, open(ARG[1])):
        m, t = r["id"].split("|"); row = ROWS[m][t]
        for j, x in enumerate(r["texts"]):
            d = exact(x); ok = bool(d) and keeps(d, text_of(row)); n["used" if ok else "lost a value" if d else "no sentence"] += 1; n["unchanged"] += ok and d.lower() == text_of(row).lower()
            rows.append({"id": f"{m}|{t}|{j}", "prompt": g["chat_coder"](with_description(row, d) if ok else row), "n": 10})
    Path(ARG[2]).write_text("".join(json.dumps(r) + "\n" for r in rows)); print(len(rows), "prompts,", dict(n))
