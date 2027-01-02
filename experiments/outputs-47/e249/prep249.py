"""E249: a stricter check of V87's program: the description is taken apart phrase by phrase and every phrase is compared with the values that the program really returned on the task's calls. Without hidden
reasoning, so the comparison is written out and never cut off. Two wordings, the same text for every task:
  list = one line per phrase: what it requires of the values, met or not met;
  why  = the description was edited because usual solutions returned something else: list how it differs from the usual task and check that every difference shows in the values (true for the rewritten half of the
         test descriptions, see E247).
Writes test_list.jsonl / test_why.jsonl (the 151 disputed rewritten test tasks of E248) and style_*.jsonl / orig_*.jsonl (labelled tasks, V87's voted answer). Usage: prep249.py. Written with Claude."""
import sys; sys.path[:0] = ["../e216", "../e213"]
from common216 import *
H9 = Path(__file__).resolve().parent; J = lambda p: [json.loads(l) for l in open(O / p)]
FORMAT = """- A format written with names or brackets is literal, with the values in place of the names: for a=1, b=2, c=3 the format {a:(b,c)} is {1: (2, 3)}. "..." means that more items follow on the same level, without extra brackets.
- A plural asks for a list of all of them, even if there is only one.
- If the description lists the arguments, the calls pass them in that order, whatever the parameters are called.
- "String representation" means str() of a plain list, dict or set. Tuples are shown as they are."""
TOP = """{task}

This program was written for the description:
{code}

On the calls above it returned:
{results}

These values come from the program, not from the task. They are not expected answers and may be wrong.
"""
LIST = TOP + """
Check the values against the description, phrase by phrase.
1. Go through the description from left to right. Write one line for every phrase, also for adjectives, plurals, quoted text, brackets and additions after a comma: the phrase | what it requires of the values for these calls | met or not met. If the values would be the same without a phrase, although it could matter in one of the calls, the program probably ignored it: not met.
""" + FORMAT + """
2. For every phrase that is not met, write what the calls have to return instead.
3. Write the final function `{entry}` in one ```python block with the imports it needs and no tests or examples. If every phrase is met, repeat the program unchanged."""
WHY = TOP + """
The description above is the edited version of a shorter one. It was edited because the usual solutions returned something else than what is wanted. So details that look unusual, redundant or very exact were added on purpose: they say how the wanted values differ from what the usual solution returns.
1. Which usual task does the description resemble, and what does the usual solution return for these calls?
2. List every detail in which the description differs from this usual task or is more exact than necessary, and say how each one shows in the wanted values.
""" + FORMAT + """
3. Compare with the values that the program returned: is every one of these details visible in them? If not, write what the calls have to return instead.
4. Write the final function `{entry}` in one ```python block with the imports it needs and no tests or examples. If every detail is already right, repeat the program unchanged."""
def ask(row, code, kind): return [{"role": "user", "content": {"list": LIST, "why": WHY}[kind].replace("{task}", g["with_calls"](row)).replace("{code}", g["fenced"](code)).replace("{results}", g["call_results"](row, code)).replace("{entry}", row["entry_point"])}]
if __name__ == "__main__":
    P87 = json.load(open(O / "v87nb/w87_base.json")); W = json.load(open(O / "e244/lab.winners.json")); LAB = {r["id"][2:]: r["messages"] for r in J("e244/lab.jsonl")}; K = [r["id"].split("|")[-1] for r in J("e244/test_rwA.jsonl")]
    code_of = lambda m: re.search(r"```python\n(.*?)\n?```", m[1]["content"], re.S).group(1)
    sets = {"test": [(f"test|{t}", ROW[t], P87[t]["code"]) for t in K]}
    for s, rows in (("style", VAL), ("orig", ROW)): sets[s] = [(k, rows[k.split("|")[1]], code_of(m)) for k, m in LAB.items() if k.startswith(s + "|")]
    for s, items in sets.items():
        for kind in ("list", "why"):
            out = list(g["sandbox_pool"].map(lambda x: {"id": x[0], "messages": ask(x[1], x[2], kind)}, items)); (H9 / f"{s}_{kind}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in out)); print(s, kind, len(out), "prompts, average characters", sum(len(r["messages"][0]["content"]) for r in out) // len(out))
    if "show" in sys.argv: print(ask(ROW["MBPP/391"], P87["MBPP/391"]["code"], "list")[0]["content"]); print("=" * 30); print(ask(ROW["MBPP/143"], P87["MBPP/143"]["code"], "why")[0]["content"])
