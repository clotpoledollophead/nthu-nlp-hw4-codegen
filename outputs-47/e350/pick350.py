"""E350: show = 25 random sentences next to their programs, for the check of rule 1 (does the sentence contradict the program or miss the behaviour that sets it apart?). pick = 200 random tasks of the written ones (saves GPU time; fixed seed, before any answer exists) -> exact350.json,
refs350.json (all of them stay in exact350_all.json). Usage: pick350.py show|pick. Written with Claude."""
import json, os, random, sys
H = os.path.dirname(os.path.abspath(__file__)); E = json.load(open(f"{H}/exact350_all.json" if os.path.exists(f"{H}/exact350_all.json") else f"{H}/exact350.json")); P = json.load(open(f"{H}/targets350.json")); Z = json.load(open(f"{H}/pool350.json"))
if sys.argv[1] == "show":
    M = {r["id"]: r["messages"][-1]["content"] for r in map(json.loads, open(f"{H}/in350.jsonl"))}
    for n, t in enumerate(random.Random(25).sample(sorted(E), 25), 1): print(f"=== {n}. {t} ({P[t]['kind']}, {P[t]['count']} programs)\n{M[t].replace(chr(10) * 2, chr(10))}\n>>> {E[t]}\n")
else:
    T = sorted(random.Random(350).sample(sorted(E), min(200, len(E))), key=lambda t: int(t[5:])); json.dump(E, open(f"{H}/exact350_all.json", "w"), indent=0); json.dump({t: E[t] for t in T}, open(f"{H}/exact350.json", "w"), indent=0); json.dump({t: P[t]["out"] for t in T}, open(f"{H}/refs350.json", "w"))
    print(len(T), "of", len(E), "chosen:", {k: sum(P[t]["kind"] == k for t in T) for k in ("usual", "other")}, "| from exact tasks", sum(not Z[t]["own"] for t in T))
