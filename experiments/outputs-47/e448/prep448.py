"""E445/E448: the memory evidence M for the short descriptions and the new results of Qwen3.5-9B's and Qwen3-8B's programs, by the rules written before any output (EXPERIMENTS.md, 12-26 17:37 and 17:49).
M = mean of six equal groups: the six old forms; Coder-7B after similar solved tasks (header page middle near24); Coder-7B after other solved tasks (rand header page middle, quirk, hundred); Coder-7B names; Qwen3.5-9B (header35 page35 rand35 names35); Qwen3-8B (header3 page3 rand3 names3).
New results: at least a tenth in the mean of header and page of one of the two other models, never compared in version 101, at most two per task. Go on only if at least two tasks (labelled ones without the rule tasks, practice set) that are wrong now get their right result.
Writes groups448.json {"MODE|TASK": [five groups {result: share}]} (the first group is the notebook's own plain evidence) and new448.json for src448.py. Usage: prep448.py -> exit code 0 = go on, 3 = stop, 4 = shares missing. Generative AI usage: written with help from Claude."""
import csv, json, os, sys
H8_ = os.path.dirname(os.path.abspath(__file__)); O8_ = os.path.dirname(H8_); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{O8_}/v89nb"); csv.field_size_limit(10**9)
from score89 import BE, L, V, old
OWN8 = json.load(open(f"{O8_}/v89nb/own89.json")); DOUBT = {f"MBPP/{x}" for x in "143 159 452 857 838".split()}; KEEP8 = set(json.load(open(f"{O8_}/e308/kept308_form.json"))) - DOUBT
GROUPS = [["e426/shares_header", "e426/shares_page", "e426/shares_middle", "e430/shares_near24"], ["e430/shares_rand_header", "e430/shares_rand_page", "e430/shares_rand_middle", "e430/shares_quirk", "e430/shares_hundred"], ["e430/shares_names"],
          ["e430/shares_header35", "e444/shares_page35", "e444/shares_rand35", "e444/shares_names35"], ["e430/shares_header3", "e444/shares_page3", "e444/shares_rand3", "e444/shares_names3"]]
missing = [f for G in GROUPS for f in G if not os.path.exists(f"{O8_}/{f}.json")]; print("shares missing:", missing or "none")
SH = {f: json.load(open(f"{O8_}/{f}.json")) for G in GROUPS for f in G if f not in missing}
def mean(files, i):
    out = {}
    for f in files:
        for r, s in SH[f].get(i, {}).items(): out[r] = out.get(r, 0) + s / len(files)
    return out
tasks = [i for i in SH["e426/shares_header"]]
if not missing: json.dump({i: [mean(G, i) for G in GROUPS] for i in tasks}, open(f"{H8_}/groups448.json", "w"))
if missing: sys.exit(4)
PR = {f: json.load(open(f"{O8_}/{f.replace('shares_', 'programs_')}.json")) for G in GROUPS[3:] for f in G[:2]}; CT = {m: json.load(open(f"{O8_}/v89nb/cache/comp_{m}{t}.json")) for m, t in (("test", "_v101"), ("orig", "_v101"), ("short2", "_ek"))}; seen = {}
for m, D in CT.items():
    for k, c in D.items(): seen.setdefault(f"{m}|{k.split('|')[0]}", set()).add(c["new"])
NEW, hit, other = {}, [], 0
for i in tasks:
    m, t = i.split("|"); answer = V.K(old[t]) if m == "test" else V.K(L[m][t]["answer"]) if L[m][t]["answer"] else None; best = {}
    for G in GROUPS[3:]:
        for r, s in mean(G[:2], i).items():
            if s >= 0.1 and r != answer and r not in seen.get(i, ()): best[r] = max(best.get(r, 0), s)
    top = sorted(best, key=lambda r: -best[r])[:2]; P = [[c for f in PR for c in PR[f].get(i, {}).get(r, [])][:6] for r in top]; NEW[i] = {"groups": [mean(G, i) for G in GROUPS], "new": [p for p in P if p]}
    if m != "test" and top and (m == "orig" and t not in BE or m == "short2" and t in KEEP8):
        ref = V.K(L[m][t]["ref"])
        if answer != ref: hit += [(m, t[5:], round(best[ref], 2))] if ref in top else []; other += ref not in top
        else: other += 1
print("new results (tasks, results):", {m: (sum(bool(x["new"]) for i, x in NEW.items() if i.startswith(m + "|")), sum(len(x["new"]) for i, x in NEW.items() if i.startswith(m + "|"))) for m in CT}, "| tasks that are wrong now and get their right result:", hit or "none", "| other labelled or practice tasks with new results:", other)
json.dump(NEW, open(f"{H8_}/new448.json", "w")); go = len(hit) >= 2
if not go:  # the second round is still needed for the slower looks of comparisons that only M makes possible, without new results
    for x in NEW.values(): x["new"] = []
    json.dump(NEW, open(f"{H8_}/new448.json", "w"))
print("->", "go on with the new results" if go else "no new results; only the comparisons that M makes possible are asked"); sys.exit(0 if go else 3)
