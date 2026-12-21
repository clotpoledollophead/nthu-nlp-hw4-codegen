"""V42: judge prompts from vote31 --dump-top2 (both orders per task). Usage: prep42.py DUMP.jsonl RATIO OUT.jsonl [ids.txt]
The dump's a_ok / b_ok fields (offline correctness) are never shown to the model."""
# Generative AI usage: written with help from Claude (Anthropic).
import json, sys
dump, ratio, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
keep = set(open(sys.argv[4]).read().split()) if len(sys.argv) > 4 else None
SYS = ("You check which of two candidate implementations of a Python function follows the task description. Both were "
       "run on the same inputs; you see only their return values. Decide which option's return values are what the "
       "description asks for (types, order, formatting, edge cases).")
short = lambda v: (lambda t: t if len(t) <= 400 else t[:400] + " ...")(repr(v))
n = 0
with open(out, "w") as f:
    for x in map(json.loads, open(dump)):
        if x["ratio"] < ratio or (keep is not None and x["task_id"] not in keep):
            continue
        for tag, (p, q) in (("AB", (x["a"], x["b"])), ("BA", (x["b"], x["a"]))):
            lines = [f"Input {i + 1}: {inp}\n  A returns: {short(u)}\n  B returns: {short(v)}"
                     for i, (inp, u, v) in enumerate(zip(x["inputs"], p, q))]
            user = (f"Task description:\n{x['desc']}\n\nReturn values on each input:\n" + "\n".join(lines) +
                    "\n\nWhich option follows the description? Think it through, then end with a final line exactly "
                    "'Answer: A' or 'Answer: B'.")
            f.write(json.dumps({"id": f"{x['task_id']}|{tag}", "messages": [{"role": "system", "content": SYS},
                                                                         {"role": "user", "content": user}]}) + "\n")
            n += 1
print(n, "judge prompts")
