"""E464, second step: which sentences contain a slip, by at least two of the four answers (Qwen3.5-9B and Qwen3-8B, two each)?  Usage: slip464.py.  Writes flagged464.json.  Generative AI usage: written with help from Claude."""
import json, os, re
from collections import Counter, defaultdict
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(H); S = {r["id"]: r["messages"][0]["content"].split("\n\nImplement")[0] for r in map(json.loads, open(f"{H}/in_slip.jsonl"))}; NAME = {r["id"]: re.search(r"def\s+(\w+)", r["messages"][0]["content"])[1] for r in map(json.loads, open(f"{H}/in_slip.jsonl"))}
words = lambda s: {w.lower() for w in re.findall(r"[A-Za-z]+", s)}; parts = lambda n: {p.lower() for p in re.findall(r"[A-Z]?[a-z]+|[A-Z]+(?![a-z])", n)}
votes, texts, stat = defaultdict(Counter), defaultdict(list), Counter()
for model in ("q35", "q3"):
    for r in map(json.loads, open(f"{H}/slip_{model}.jsonl")):
        for x in r["texts"]:
            m = re.findall(r"(?im)^\W*slip\W*:\W*(.*)$", x); stat[model, "answers"] += 1
            if not m: stat[model, "no last line"] += 1; continue
            if re.match(r"(?i)none", m[-1]): stat[model, "none"] += 1; continue
            q = re.search(r"[\"“'`*]*(.+?)[\"”'`*]*\s+should be\s+[\"“'`*]*(.+?)[\"”'`*.]*\s*$", m[-1])
            if not q: stat[model, "not readable"] += 1; continue
            a, b = q[1].strip().lower(), q[2].strip().lower(); kind = "sentence" if a != b and words(a) & words(S[r["id"]]) and not words(a) <= parts(NAME[r["id"]]) else "name or same"; stat[model, kind] += 1; votes[r["id"]][kind, a, b] += 1; texts[r["id"], a, b].append((model, x))
print({f"{a} {b}": n for (a, b), n in sorted(stat.items())}); out = {}
for i in sorted(votes, key=lambda i: (i.split("|")[0], int(i.split("/")[1]))):
    n = Counter()
    for (kind, a, b), k in votes[i].items(): n[kind] += k
    if n["sentence"] >= 2: top = max(((k, a, b) for (kind, a, b), k in votes[i].items() if kind == "sentence")); out[i] = {"votes": n["sentence"], "from": top[1], "to": top[2], "text": texts[i, top[1], top[2]][0][1]}; print(f"  {i:16} {n['sentence']}/4  '{top[1]}' -> '{top[2]}' | {NAME[i]} | {S[i][:130]}")
print("one vote only:", [(i, a, b) for i in votes for (kind, a, b), k in votes[i].items() if kind == "sentence" and i not in out][:25]); json.dump(out, open(f"{H}/flagged464.json", "w")); print("flagged:", Counter(i.split("|")[0] for i in out))
