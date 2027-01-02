"""E447: how likely are the programs behind the two results of a comparison after eight solved tasks with an exact description (header form of E442)? Exact test descriptions, labelled tasks in their exact wording, pairs with a known right result (E350). Per result at most four programs (E432's choice).
Usage: make447.py -> in447.jsonl (for the notebook's worker, kind "reverse"), index447.json. Generative AI usage: written with help from Claude."""
import json, os, sys
H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7); sys.argv = ["x"]
def part(path, end):
    """The definitions at the beginning of an earlier script, without the part that writes its files."""
    s = open(path).read(); assert s.count(end) == 1; space = {"__name__": "part", "__file__": path}; exec(compile(s.split(end)[0], path, "exec"), space); return space
A = part(f"{O7}/e432/make432.py", "L, INDEX, seen, none = "); B = part(f"{O7}/e442/make442.py", "jobs = [("); E, ROW, pick, END = B["E"], B["ROW"], A["pick"], A["END"]
TEXT = {**B["text"], **{("pairs2", t): E.clean_(r["prompt"]) for t, r in json.load(open(f"{O7}/v89nb/cache/lab89.json"))["pairs2"].items()}}
L, INDEX, seen, none = [], {}, set(), 0
for m in ("test", "style", "pairs2"):
    for k, p in json.load(open(f"{H7}/pairs_{m}.json")).items():
        t = k.split("|")[0]; text = TEXT[m, t]
        for w in ("old", "new"):
            r = p[f"{w}_key"]
            if (m, t, r) in seen: continue
            seen.add((m, t, r)); P = pick(p[w], ROW[t])[:4]; none += not P; prefix = E.header_form(t, text, E.nearest(t, text))
            for n, x in enumerate(P): i = str(len(L)); L.append({"id": i, "prefix": prefix, "target": x + END}); INDEX[i] = [m, t, r, n, "near"]
open(f"{H7}/in447.jsonl", "w").write("".join(json.dumps(x) + "\n" for x in L)); json.dump(INDEX, open(f"{H7}/index447.json", "w")); print(len(seen), "results,", len(L), "programs; results without a program that fits:", none, "| longest", max(len(x["prefix"]) + len(x["target"]) for x in L))
