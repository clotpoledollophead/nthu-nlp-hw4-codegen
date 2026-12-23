"""E226: the choice between the results of different programs, with more help in the prompt (the same text for every task, no hand-written text about a single one):
  W  = 4 solved choices in front: the most similar homework train/dev tasks on which the programs disagreed too, with the right option marked (the task itself is never among them),
  K  = the shortest program of every option next to its results, KW = both.
Everything else (options, their order, similar solved tasks, short guide) is the text of E214b/E221, so each kind differs from it in one thing. Usage: prep226.py orig|style|known|test W|K|KW OUT.jsonl
Written with Claude."""
import sys
sys.path.insert(0, "../e216"); sys.path.insert(0, "../e214"); from common216 import *
import prep214 as A, prep214b as B, random
V = A.V; H = Path(__file__).resolve().parent; Q = {"orig": "../e221/kb.jsonl", "style": "../e214/vb.jsonl", "known": "../e214/k.jsonl", "test": "../e214/tb.jsonl"}; un = lambda k: json.loads(k) if isinstance(k, str) and k else (k or [])
OLD = {"orig": "../e221/kb.jsonl", "style": "../e214/vb.jsonl", "known": "../e214/kb.jsonl", "test": "../e214/tb.jsonl"}  # the same questions without the new help
REFS = {t: V.K(un(v)) for t, v in json.load(open(O / "e209/ref.json")).items()}; CODES = json.load(open(H / "codes226.json")); CODES["test"] = json.load(open(H / "codes226t.json")) if (H / "codes226t.json").exists() else {}; LAB = json.load(open(H / Q["orig"].__add__(".options.json"))); SOLVED = {t for t, q in LAB.items() if REFS[t] in map(V.K, q["options"])}
rows = {"orig": ROW, "style": VAL, "known": ROW, "test": ROW}; DECIDE = "Decide which option fits the description."
def programs(text, s, t, opts, order, most):
    for letter, i in zip("ABCDEF", order): text = text.replace(f"Option {letter}:\n", f"Option {letter}, program:\n```python\n{g['shorten'](CODES[s][t][V.K(opts[i])].strip(), most)}\n```\nResults:\n", 1)
    return text
def worked(row, code, k=4):
    parts = []
    for e in g["similar_examples"](row, 500):
        t = e["task_id"]
        if t not in SOLVED or t == row["task_id"]: continue
        opts = LAB[t]["options"]; right = next(o for o in opts if V.K(o) == REFS[t]); show = [right] + [o for o in opts if V.K(o) != REFS[t]][:3]; random.Random(t).shuffle(show); r = ROW[t]; lines = []
        d = re.sub(r"\s*https?://\S+|\s*geeksforgeeks\S+", "", " ".join(RAW[t]["prompt"].split("\n\nImplement")[0].split())); calls = [f"{r['entry_point']}{s if s.endswith(',)') is False else s[:-2] + ')'}" for s in r["inputs"]]
        pick = sorted(range(len(calls)), key=lambda i: (-len({V.K([o[i]]) for o in show}), i))[:3]  # the calls on which the options differ most
        for letter, o in zip("ABCD", show):
            lines += [f"Option {letter}" + (f", program:\n```python\n{g['shorten'](CODES['orig'][t][V.K(o)].strip(), 500)}\n```\nResults:" if code else ":")] + [f"  {g['shorten'](calls[i], 160)} -> {A.short(o[i], 160)}" for i in sorted(pick)]
        parts.append(f"Solved example {len(parts) + 1}: {d}\n" + "\n".join(lines) + f"\nRight: Option {'ABCD'[[V.K(o) for o in show].index(REFS[t])]}")
        if len(parts) == k: break
    assert len(parts) == k
    return "The tasks below come from one collection. For each of them, several programmers read the description and wrote the function, and their programs returned different results. First, some solved examples. They show how the author of the descriptions means them.\n\n" + "\n\n".join(parts) + "\n\nNow decide the following task.\n\n"
if __name__ == "__main__":
    s, kind, out = sys.argv[1], sys.argv[2], Path(sys.argv[3]); opt = json.load(open(H / (Q[s] + ".options.json"))); old = {x["id"]: x["messages"][0]["content"] for x in map(json.loads, open(H / OLD[s]))}; P = []
    for t, q in opt.items():
        for k, order in enumerate(q["orders"]):
            text = B.question(rows[s][t], q["options"], order)[0]["content"]; i = f"J|{t}|{k}"; assert text == old[i] and text.count(DECIDE) == 1, i  # exactly the earlier question
            if "K" in kind: text = programs(text, s, t, q["options"], order, 900)
            P.append({"id": i, "messages": [{"role": "user", "content": (worked(rows[s][t], "K" in kind) if "W" in kind else "") + text}], "n": 1})
    out.write_text("".join(json.dumps(x) + "\n" for x in P)); json.dump(opt, open(str(out) + ".options.json", "w"))
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained("Qwen/Qwen3.5-9B", revision="c202236235762e1c871ad0ccb60c8ee5ba337b9a"); n = sorted(len(tok(p["messages"][0]["content"])["input_ids"]) for p in P); print(s, kind, len(opt), "tasks,", len(P), "questions, tokens: median", n[len(n) // 2], "max", n[-1])
    if "show" in sys.argv: print(P[0]["messages"][0]["content"])
