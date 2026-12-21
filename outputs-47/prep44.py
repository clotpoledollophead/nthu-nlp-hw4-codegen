"""V44: disagreement notes for Qwen3 rewriting, from vote31 --dump-top2. Usage: prep44.py DUMP RATIO OUT.jsonl IDS.txt
For each task whose runner-up has >= RATIO of the winner's votes: the first input where the top two groups differ and
both outputs (never which one is right; the dump's a_ok/b_ok are not used). Writes {task_id, hint}."""
# Generative AI usage: written with help from Claude (Anthropic).
import json, random, sys
dump, ratio, out, ids = sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4]
short = lambda v: (lambda t: t if len(t) <= 300 else t[:300] + " ...")(repr(v))
rng = random.Random(0); n = 0
with open(out, "w") as f, open(ids, "w") as g:
    for x in map(json.loads, open(dump)):
        if x["ratio"] < ratio: continue
        diff = [i for i, (u, v) in enumerate(zip(x["a"], x["b"])) if json.dumps(u) != json.dumps(v)]
        if not diff: continue
        i = diff[0]; u, v = x["a"][i], x["b"][i]
        if rng.random() < 0.5: u, v = v, u  # no hint which group is ahead
        hint = (f"Note: two earlier attempts disagree on the input {x['inputs'][i]}: one returns {short(u)}, the other "
                f"returns {short(v)}. Work out from the description which result is right (or whether both are wrong), "
                f"then write the function.")
        f.write(json.dumps({"task_id": x["task_id"], "hint": hint}) + "\n"); g.write(x["task_id"] + "\n"); n += 1
print(n, "hints")
