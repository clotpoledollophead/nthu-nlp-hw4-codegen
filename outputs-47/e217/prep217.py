"""E217 (12-23, user: "try other methods to fix the affected tasks"): more general ways to settle disputed tasks, the same text for every task. All prompts contain E216's five similar solved tasks
and short guide; options and random orders are those of E214.
  M = the model sees the different results and writes its own program (it may find a new answer; 2 samples for each of 2 orders)
  D = choice, but the model must name the words of the description that decide between the options
  K = choice, with the shortest program of every option next to its results
  C = like E216's ES (examples and guide, no results shown), with two more general lines: named terms, and "look at every call"; 4 samples
Usage: prep217.py known|val M|D|K|C OUT.jsonl. Written with Claude."""
import sys
sys.path.insert(0, "../e216"); sys.path.insert(0, "../e214"); sys.path.insert(0, "../v85nb"); from common216 import *
import prep214 as A, prep214b as B
from collections import Counter
TERM = "- If the description uses a named term (a number sequence, a formula, an algorithm), recall its definition and some values you are sure of, and check the result against them."
GUIDE_M = SHORT.replace("\nSettle each point once, then write the code.", "\n" + TERM + "\nSettle each point once, then write the code."); GUIDE_D = B.GUIDE_C.replace("\nSettle each point once, then decide.", "\n" + TERM + "\nSettle each point once, then decide.")
HEAD = "Several programmers read this description and wrote the function. Their programs returned different results. At most one option is what the author of the description wants."
assert A.ASK.count(HEAD) == 1 and TERM in GUIDE_M and TERM in GUIDE_D
WRITE = """Write the complete Python function `{entry}` that returns what the author of the description wants. One of the results above may be right, or none of them. Find the words of the description that decide between the results, check every result against each phrase, and then write the function. Give the final code in one ```python block with the imports it needs and no tests or examples."""
DIFF = """Compare the options with each other. For every difference between two options, find the words of the description that settle it. Do not prefer an option because it looks more usual: the author added words exactly where the usual reading would go wrong, so an option that ignores a phrase is wrong. Tuples and sets are shown as lists.

End with one line: "Answer: X", where X is the letter of the option."""
def solo(row):
    """C = plain first answers with examples and the guide, extended by the named-term line and the hint to look at every call."""
    guide = GUIDE_M.replace("\n" + TERM, "\n" + TERM + "\n" + CALLS); assert guide != GUIDE_M
    return [{"role": "user", "content": g["with_calls"](row) + "\n\n" + examples(row, 5) + "\n\n" + guide + "\n\n" + g["QWEN3_TASK"].format(entry=row["entry_point"])}]
def base(row, opts, order, codes=None):
    text = A.question(row, opts, order)[0]["content"]; text = text[:text.index("Decide which option fits the description.")]
    if codes:
        for letter, i in zip("ABCDEF", order):
            c = codes.get(i)
            if c: text = text.replace(f"Option {letter}:\n", f"Option {letter}, program:\n```python\n{g['shorten'](c.strip(), 900)}\n```\nResults:\n", 1)
    return text
def prompt217(kind, row, opts, order, codes=None):
    text = base(row, opts, order, codes if kind == "K" else None)
    if kind == "M": text = text.replace(HEAD, "Several programmers read this description and wrote the function. Their programs returned different results.").replace("\nOption ", "\nResult ") + examples(row, 5) + "\n\n" + GUIDE_M + "\n\n" + WRITE.format(entry=row["entry_point"])
    else: text += examples(row, 5) + "\n\n" + GUIDE_D + "\n\n" + (DIFF if kind == "D" else A.ASK[A.ASK.index("Decide which option"):])
    return [{"role": "user", "content": text}]
def shortest(t, opts):
    """For the known tasks: the shortest saved program of every option."""
    import orig87
    m = orig87.old[t]; pool = A.V.TEST[t]; best = {}
    for n in ("c7", "q3", "q3first", "q35"):
        for code, o in zip(m[n], pool[n]):
            for i, x in enumerate(opts):
                if o and A.V.K(o) == A.V.K(x) and (i not in best or len(code) < len(best[i])): best[i] = code
    return best
CALLS = "- Look at every call. If one of them differs from the others (another type or shape, an empty value, equal items), a phrase of the description says what happens then."
if __name__ == "__main__":
    part, kind, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    if kind == "C":  # all 24 known tasks, or the disputed labelled ones
        ids = KNOWN if part == "known" else list(json.load(open("../e214/v.jsonl.options.json"))); P = [{"id": f"C|{t}", "messages": solo((ROW if part == "known" else VAL)[t]), "n": 4} for t in ids]
        out.write_text("".join(json.dumps(x) + "\n" for x in P)); print("C", len(P), "prompts, average characters", sum(len(p["messages"][0]["content"]) for p in P) // len(P)); print(P[1]["messages"][0]["content"] if "show" in sys.argv else ""); sys.exit()
    Q = json.load(open(f"../e214/{'k' if part == 'known' else 'v'}.jsonl.options.json")); rows = ROW if part == "known" else VAL; P = []
    for t, q in Q.items():
        codes = shortest(t, q["options"]) if kind == "K" else None
        for k, order in enumerate(q["orders"][:2] if kind == "M" else q["orders"]): P.append({"id": f"{'M' if kind == 'M' else 'J'}|{t}|{k}", "messages": prompt217(kind, rows[t], q["options"], order, codes), "n": 2 if kind == "M" else 1})
    out.write_text("".join(json.dumps(x) + "\n" for x in P)); json.dump(Q, open(str(out) + ".options.json", "w")); print(kind, len(Q), "tasks,", len(P), "prompts, average characters", sum(len(p["messages"][0]["content"]) for p in P) // len(P))
    if "show" in sys.argv: print(next(p for p in P if "/452|" in p["id"])["messages"][0]["content"])
