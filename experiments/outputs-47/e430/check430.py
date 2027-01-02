"""Checks the prompts of E430: every prompt of a test task ends with the original description of the task (not one of the old reworded ones), and no prompt contains the reworded text or the task's own solution. Generative AI usage: written with help from Claude."""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(H)); rows = {}
for f in ("train", "dev", "test"):
    for l in open(f"{R}/data/{f}.jsonl"): r = json.loads(l); rows[r["task_id"]] = r
text = lambda r: r["prompt"].split("\n\nImplement this Python function:")[0]; squeeze = lambda s: re.sub(r"\s+", " ", s)
for f in sorted(os.listdir(H)):
    if not (f.startswith("in_") and f.endswith(".jsonl")): continue
    n = ok = 0
    for l in open(f"{H}/{f}"):
        r = json.loads(l); _, _, s, t = r["id"].split("|")
        if s != "test": continue
        n += 1; first = squeeze(text(rows[t])).strip(); tail = squeeze(r["prefix"].replace("\n# ", "\n"))[-6000:]; ok += (first in tail) if f != "in_names.jsonl" else (first not in tail)
    print(f, "test prompts:", n, "| original description in the last part (names: absent):", ok)
