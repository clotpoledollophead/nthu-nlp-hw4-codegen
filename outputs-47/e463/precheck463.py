"""E463, first check: how often do the reference programs of train / dev have an unusual layout, and how often the programs that Coder-7B writes?  Usage: precheck463.py.  Generative AI usage: written with help from Claude."""
import json, os, sys
from collections import Counter
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(H); sys.path.insert(0, H)
from layout463 import main_function, unusual
R = [json.loads(l) for f in ("train", "dev") for l in open(f"{O}/../data/{f}.jsonl")]; name = {r["task_id"]: r["entry_point"] for r in R}
def show(label, us):
    us = [u for u in us if u is not None]; print(f"{label:46} {len(us):6} programs, unusual {sum(map(bool, us)) / len(us):6.1%} |", " ".join(f"{k} {v / len(us):.0%}" for k, v in sorted(Counter(c for u in us for c in u).items())))
show("reference programs of train and dev", [unusual(main_function(r["code"], r["entry_point"])) for r in R if r.get("code")])
for label, f in (("7B, header", "e368/out_header"), ("7B, page", "e368/out_page"), ("7B, recite", "e368/out_recite"), ("7B, middle", "e370/out_middle"), ("7B, cpp", "e370/out_cpp"), ("7B, step 8 (eight solved tasks in front)", "e233/raw_7b")):
    u = []
    for r in map(json.loads, open(f"{O}/{f}.jsonl")):
        t = r["id"].split("|")[-1]
        if (r["id"].split("|")[-2:-1] or ["orig"])[0] == "orig" and t in name: u += [unusual(main_function(x, name[t])) for x in r["texts"]]
    if u: show(label, u)
