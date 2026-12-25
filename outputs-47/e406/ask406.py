"""E406: joins the missing prompts of one step (todo_TAG/MODE_NAME.jsonl), without the practice tasks that are not in the filtered practice set (they are never scored). Usage: ask406.py TAG NAME "MODES" OUT. Written with Claude."""
import json, os, random, sys
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(H); tag, name, modes, out = sys.argv[1:]
kept = set(json.load(open(f"{O}/e308/kept308_form.json"))) - {f"MBPP/{x}" for x in "143 159 452 857 838".split()}; P = json.load(open(f"{H}/short2_prompts.json")); keep = [p for t, p in P.items() if t in kept]; D, n = {}, 0
for m in modes.split():
    f = f"{O}/v89nb/todo{tag}/{m}_{name}.jsonl"
    for r in map(json.loads, open(f)) if os.path.exists(f) else []:
        if m == "short2" and not any(r["messages"][0]["content"].startswith(p) for p in keep): n += 1; continue
        D[r["id"]] = r
L = [D[i] for i in sorted(D)]; random.Random(89).shuffle(L); open(out, "w").write("".join(json.dumps(r) + "\n" for r in L)); print(name, len(L), "prompts,", n, "of unused practice tasks left out")
