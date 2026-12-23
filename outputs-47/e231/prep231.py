"""E231: a quick judge that has seen many solved picks. The four worked examples of E226 (W) were the most useful quick signal, so here the model gets all solved picks of the homework's train/dev
tasks as examples (description, results of different programs, the right option) and then one more item; the probability of each option letter is read off. No reasoning, no text about a single task.
Labelled questions: the tasks are split in two halves, and a question only sees examples of the other half (both wordings of a task are in the same half). Affected and test tasks: all examples.
Kinds: M = results only (every example), MS = M and then the 4 most similar solved picks again, right before the question, MK = with the shortest program of each option (24 examples). 8 random orders of the options. Run in e226/. Usage: prep231.py [test]. Written with Claude."""
import sys; sys.path.insert(0, "."); from prep226 import *
OUT = H.parent / "e231"; TEST = "test" in sys.argv[1:]; ORDERS = 8
half = {t: i % 2 for i, t in enumerate(random.Random(231).sample(sorted(set(ROW) & {r["task_id"] for r in map(json.loads, [l for f in ("train", "dev") for l in open(O.parent / f"data/{f}.jsonl", encoding="utf-8-sig")])}, key=lambda t: int(t[5:])), 134))}
clean = lambda text: re.sub(r"\s*https?://\S+|\s*geeksforgeeks\S+", "", " ".join(text.split("\n\nImplement")[0].split()))
def item(s, t, opts, code):
    """One item in the common form; opts in the order in which they are shown."""
    r = rows[s][t]; calls = [f"{r['entry_point']}{x[:-2] + ')' if x.endswith(',)') else x}" for x in r["inputs"]]; pick = sorted(sorted(range(len(calls)), key=lambda i: (-len({V.K([o[i]]) for o in opts}), i))[:3]); lines = [f"Description: {clean(r['prompt'])}", f"def {r['prompt'].split('def ')[-1].split(':')[0].strip()}:"]
    for letter, o in zip("ABCDEF", opts):
        if code: lines.append(f"Option {letter}: {g['shorten'](CODES[s][t][V.K(o)].strip(), 420)}")
        lines += ([f"Option {letter}:"] if not code else []) + [f"  {g['shorten'](calls[i], 110)} -> {A.short(o[i], 130)}" for i in pick]
    return "\n".join(lines) + "\nAnswer:"
def examples_text(ids, code, first=1):
    parts = []
    for n, t in enumerate(ids, first):
        opts = LAB[t]["options"]; right = next(o for o in opts if V.K(o) == REFS[t]); show = [right] + [o for o in opts if V.K(o) != REFS[t]][:3]; random.Random(f"231{t}").shuffle(show); parts.append(f"### Item {n}\n{item('orig', t, show, code)} {'ABCD'[[V.K(o) for o in show].index(REFS[t])]}")
    return "\n\n".join(parts)
def near(row, k=4): return [e["task_id"] for e in g["similar_examples"](row, 500) if e["task_id"] in SOLVED and e["task_id"] != row["task_id"]][:k][::-1]  # the most similar one last
def prefix(ids, code):
    return "Every item below gives the one-sentence description of a Python function from the same collection and the results that different programs for it returned. Exactly one option shows what the author of the description wants.\n\n" + examples_text(ids, code) + "\n\n"
if __name__ == "__main__":
    solved = random.Random(7).sample(sorted(SOLVED, key=lambda t: int(t[5:])), len(SOLVED)); P = {(h, c): prefix([t for t in solved if h is None or half[t] != h][:24 if c else None], c) for h in (0, 1, None) for c in (False, True)}; items = []
    for s in ("test",) if TEST else ("orig", "style", "known"):
        opt = json.load(open(H / (Q[s] + ".options.json")))
        for kind in ("M", "MS", "MK"):
            c = kind == "MK"
            for t in sorted(opt, key=lambda t: (half.get(t, 2), int(t[5:]))):
                o = opt[t]["options"]; pre = P[half[t] if s in ("orig", "style") else None, c]; assert s in ("test", "known") or clean(ROW[t]["prompt"]) not in pre, t
                n = pre.count("### Item ") + 1; sim = near(rows[s][t]) if kind == "MS" else []; assert t not in sim; pre += (examples_text(sim, c, n) + "\n\n" if sim else "") + f"### Item {n + len(sim)}\n"
                for k in range(ORDERS): order = list(range(len(o))); random.Random(f"{t}{k}").shuffle(order); items.append({"id": f"let|{kind}|{s}|{t}|{k}", "text": pre + item(s, t, [o[i] for i in order], c), "order": order})
    (OUT / ("many_test_in.jsonl" if TEST else "many_in.jsonl")).write_text("".join(json.dumps(x) + "\n" for x in items)); from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained("Qwen/Qwen3-8B", revision="b968826d9c46dd6066d109eabc6255188de91218"); print(len(items), "items | prefix tokens", {str(k): len(tok(v)["input_ids"]) for k, v in P.items()}, "| longest", max(len(tok(x["text"])["input_ids"]) for x in items[::9])); print(items[0]["text"][:1500]); print("...", items[0]["text"][-700:])
