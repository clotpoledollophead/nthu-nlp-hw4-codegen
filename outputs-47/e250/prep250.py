"""E250: a checklist that is written before any result is shown (TICK, arXiv 2410.03608). Stage 1: from the description and the calls the model writes yes/no questions about the returned values. Stage 2: for every
different result of the programs the model answers these questions. Same text for every task. This file writes the inputs of worker250.py: {id, first (messages), second (template), options: [text of the results]}.
Usage: prep250.py. Writes test.jsonl (disputed test tasks with rewritten descriptions) and style.jsonl (disputed labelled tasks, wording of Qwen3-8B). Written with Claude."""
import sys; sys.path[:0] = ["../e216", "../e213"]
from common216 import *
import schemes213 as V
H0 = Path(__file__).resolve().parent
FIRST = """{task}

A program was written for this description, and you will check what it returned on the calls above. You have not seen its results yet. Prepare the checklist now: 3 to 8 questions about the returned values that can be answered with YES or NO.
- Every question tests one single requirement of the description. Quote the words that it comes from.
- YES always means that the requirement is met.
- Cover everything that the description says: what is computed or counted, how the returned value is nested, which items it contains, their order, repeated items, fixed texts, special cases, the order of the arguments. Do not leave out a phrase because it looks unimportant: programs often go wrong exactly there.
- Make the questions concrete for these calls: if you can work it out, write the value, or the part of the value, that a call has to return.
- A format written with names or brackets is literal, with the values in place of the names: for a=1, b=2, c=3 the format {a:(b,c)} is {1: (2, 3)}. "..." means that more items follow on the same level.
- Tuples, sets and lists will all be shown as lists, so do not ask about this difference. Do not ask about the code, and do not invent requirements.
Write one question per line, numbered, and nothing else."""
SECOND = """{task}

A program returned these values (tuples and sets are shown as lists):
{results}

Check these values with the following questions:
{questions}

Look at the values exactly as they are: the brackets, the order, the number of items, repeated items. Write one line per question: its number, a comparison in a few words, and then YES or NO as the last word. Write nothing else."""
def show(row, o): return "\n".join(f"{row['entry_point']}({', '.join(repr(a) for a in args)}) -> {g['shorten'](repr(v), 400)}" for args, v in zip(calls(row), o))
def calls(row):
    out = []
    for x in row["inputs"]:
        try: a = ast.literal_eval(x) if isinstance(x, str) else x
        except (ValueError, SyntaxError): a = (x,)
        out.append(a if isinstance(a, tuple) else (a,))
    return out
def item(i, row, options): return {"id": i, "first": FIRST.replace("{task}", g["with_calls"](row)), "second": SECOND.replace("{task}", g["with_calls"](row)), "options": [show(row, o) for o in options]}
if __name__ == "__main__":
    lm = json.load(open(O / "e247/split247lm.json")); TB = json.load(open(O / "e214/tb.jsonl.options.json")); K = {**json.load(open(O / "e248/key248.json")), **json.load(open(O / "e248/key248b.json"))}
    rows = [item(f"test|{t}", ROW[t], TB[t]["options"]) for t in K]; (H0 / "test.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows)); json.dump({f"test|{t}": TB[t]["options"] for t in K}, open(H0 / "test.options.json", "w")); print("test", len(rows), "tasks,", sum(len(r["options"]) for r in rows), "results")
    opts = {}
    for t, m in V.VAL.items():
        c, f = {}, {}
        for n, w in (("c7", 1), ("q3first", 5), ("q3", 5), ("q35", 5)):
            for o in m[n]:
                if o and not V.none(o): k = V.K(o); c[k] = c.get(k, 0) + w; f.setdefault(k, o)
        a = V.answer(m); top = sorted(c, key=lambda k: -c[k])[:5]
        if a and V.K(a) not in top: top.append(V.K(a)); f[V.K(a)] = a
        if len(top) > 1: opts[f"style|{t}"] = [f[k] for k in top]
    rows = [item(k, VAL[k.split("|")[1]], o) for k, o in opts.items()]; (H0 / "style.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows)); json.dump(opts, open(H0 / "style.options.json", "w")); print("style", len(rows), "tasks,", sum(len(r["options"]) for r in rows), "results")
    if "show" in sys.argv: r = next(json.loads(l) for l in open(H0 / "test.jsonl") if "MBPP/391" in l[:40]); print(r["first"]); print("=" * 20); print(r["second"].replace("{results}", r["options"][0]).replace("{questions}", "1. ...")); print("=" * 20, *r["options"], sep="\n--\n")
