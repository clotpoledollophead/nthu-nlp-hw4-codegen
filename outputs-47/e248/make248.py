"""E248: blind reading list of the disputed test tasks with rewritten (precise) descriptions: description, signature, up to three calls that separate the options, all options in random order without their sources.
The verdicts are only used to compare whole methods, never to change an answer. Writes read248.txt and key248.json. Usage: make248.py. Written with Claude."""
import json, random
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; S = json.load(open(O / "e247/split247.json")); TB = json.load(open(O / "e214/tb.jsonl.options.json")); ROW = {r["task_id"]: r for r in map(json.loads, open(O.parent / "data/test.jsonl"))}; rnd = random.Random(248)
js = lambda v, n=120: (lambda s: s if len(s) <= n else s[:n * 2 // 3] + " .. " + s[-n // 4:])(json.dumps(v, ensure_ascii=False)); ids = [t for t in TB if S["test"][t] < S["cut"]]; rnd.shuffle(ids); key, out = {}, []
for t in ids:
    opt = TB[t]["options"]; order = list(range(len(opt))); rnd.shuffle(order); key[t] = order; r = ROW[t]; n = min(map(len, opt)); d = [i for i in range(n) if len({json.dumps(o[i]) for o in opt}) > 1]
    pick, left = [], set((a, b) for a in range(len(opt)) for b in range(a))  # calls until every pair of options is separated
    for i in sorted(d, key=lambda i: (-sum(json.dumps(opt[a][i]) != json.dumps(opt[b][i]) for a, b in left), len(r["inputs"][i]) + len(js(opt[0][i])))):
        new = {(a, b) for a, b in left if json.dumps(opt[a][i]) != json.dumps(opt[b][i])}
        if new and len(pick) < 3: pick.append(i); left -= new
    out.append(f"--- {t[5:]}: {' '.join(r['prompt'].split(chr(10) * 2 + 'Implement')[0].split())} | {r['prompt'].split('def ')[-1].split(':')[0].strip()[:80]}\n" + "\n".join(f"  {' '.join(str(r['inputs'][i]).split())[:170]}\n" + "\n".join(f"    {j + 1}: {js(opt[o][i])}" for j, o in enumerate(order)) for i in pick))
(H / "read248.txt").write_text("\n".join(out) + "\n"); json.dump(key, open(H / "key248.json", "w")); print(len(ids), "tasks,", len("\n".join(out)), "characters")
