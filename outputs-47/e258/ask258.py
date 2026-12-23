"""E258, step 2: comparison questions with the results in their true Python form (typed258.json) and a short fixed form of answer. Weaknesses of E242c that this addresses: "tuples are shown as lists" made the judge reject
right answers because "neither result returns tuples"; a third of the free analyses ran out of tokens before the verdict.
Kinds: short = form "phrase | A | B", no rules; cards = the same with the rule cards that the model chose for this description (E257); long = the free analysis of E242c with typed results and the cards (= E256's judge);
prog = the two programs behind the results are shown, no arithmetic needed (E260); progcards = the same with the cards; proglong = with the programs and a free analysis, because the short
form separated far worse than the free one on the same pairs (0.68 against 0.93, stopped 12-24 00:34); proglongcards = that with the cards.
The verdict is asked in the positive form (which result is correct), because forced negative verdicts were often mixed up (E254).
The same text for every task, both orders of the results. Test: only descriptions in the exact wording (E247). Usage: ask258.py KIND -> KIND_test.jsonl, KIND_lab.jsonl. Written with Claude."""
import os, sys; KIND9 = sys.argv[1]; sys.argv = [sys.argv[0], "none"]; sys.path.insert(0, "../e257"); from make257 import *
H9 = Path(__file__).resolve().parent; T9 = json.load(open(H9 / "typed258.json"));
sys.path.append(str(O / "e282")); from common282 import common_form  # since E282 (12-24 02:50) both results of a call are shown with the same kinds of brackets; set RAW_BRACKETS=1 for the old display
def common9(t):
    """The typed results of one pair in the common form."""
    new = {i: common_form(a, t["other"][i]) if a is not None and t["other"].get(i) is not None else (a, t["other"].get(i)) for i, a in t["v87"].items()}; return {**t, "v87": {i: x for i, (x, _) in new.items()}, "other": {**t["other"], **{i: y for i, (_, y) in new.items()}}}
RAW9 = T9; T9 = T9 if os.environ.get("RAW_BRACKETS") else {k: common9(t) for k, t in T9.items()}; CHANGED9 = {k for k in T9 if any(T9[k][s] != RAW9[k][s] for s in ("v87", "other"))}  # pairs whose stored answers belong to another display
LM9 = json.load(open(O / "e247/split247lm.json"))
P9 = {k: v for p in ("test_rw", "test_all", "lab", "lab2") for k, v in json.load(open(O / f"e242/{p}.jsonl.pairs.json")).items()}
SAME = "Only the values and their arrangement matter here: a tuple counts the same as a list with the same items, and a set the same as the sorted list of its items. An element of a list is an item at its top level; a list inside a list is one element."
OPEN = "A result is correct if it keeps to everything that the description says, even if it settles in its own way something that the description leaves open, such as upper or lower case, None or -1, a list or one joined string, one more level of brackets, or the order of items when no order is given."
OPEN_RULES = "A result is correct if it keeps to everything that the description says, even if it settles in its own way something that both the description and the rules above leave open, such as upper or lower case, None or -1, or the order of items when no order is given. If a rule above says what a phrase of the description means, a result that differs from it is not correct."
END = 'End with one line: "Correct: A", "Correct: B", "Correct: both" or "Correct: neither".'
HOW = {"short": f"""Which result does what the description says? {SAME}
{OPEN}

Write at most six short lines, one for each phrase of the description that decides between the two results, in the form
"phrase": what it asks for | A: yes or no | B: yes or no
{END}""",
       "long": f"""Compare both results with the description, phrase by phrase. A result is not correct if it breaks something that the description says (what is computed or counted, which items, which order, which format, a special case), or if it is wrong when you work out the call.
{OPEN}
{SAME} Settle each point once.

{END}"""}
short9 = lambda s, n=300: s if len(s) <= n else s[:n * 2 // 3] + " ... " + s[-n // 3:]
def question9(row, k, order, ids, how):
    a, b = ("v87", "other") if order == "vo" else ("other", "v87"); t = T9[k]; call = lambda i: row["entry_point"] + re.sub(r",\s*\)$", ")", row["inputs"][int(i)].strip())
    d = sorted(sorted(t["v87"], key=lambda i: (len(row["inputs"][int(i)]) + len(short9(t[a][i])) + len(short9(t[b][i])), int(i)))[:2], key=int)
    lines = "\n".join(f"{short9(call(i))}\n  Result A: {short9(t[a][i])}\n  Result B: {short9(t[b][i])}" for i in d)
    return "\n\n".join([row["prompt"].split("\n\nIt will be called")[0].rstrip(), "Two programs were written for this description. They return different results, for example:\n\n" + lines] + ([block2(ids)] if ids is not None else []) + [HOW[how].replace(OPEN, OPEN_RULES) if ids else HOW[how]])
def bare(code, most=1600):
    """The program without comments and docstrings (their wording could decide instead of what the program does); a long one is cut in the middle."""
    import ast
    try:
        tree = ast.parse(code)
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef, ast.Module)) and node.body and isinstance(node.body[0], ast.Expr) and isinstance(getattr(node.body[0], "value", None), ast.Constant) and isinstance(node.body[0].value.value, str): node.body = node.body[1:] or [ast.Pass()]
        code = ast.unparse(tree)
    except SyntaxError: pass
    return code if len(code) <= most else code[:most * 2 // 3] + "\n    # ... (cut) ...\n" + code[-most // 3:]
OPEN_P = "A program is correct if its results keep to everything that the description says, even if it settles in its own way something that the description leaves open, such as upper or lower case, None or -1, a list or one joined string, one more level of brackets, or the order of items when no order is given."
OPEN_P_RULES = "A program is correct if its results keep to everything that the description says, even if it settles in its own way something that both the description and the rules above leave open, such as upper or lower case, None or -1, or the order of items when no order is given. If a rule above says what a phrase of the description means, a program that does something else is not correct."
PROG = f"""Which program does what the description says? {SAME}
{OPEN_P}

The programs were run, so the results above are certain. Do not work out the calls again; compare what the two programs do. Write at most five short lines:
Difference: what program A does and what program B does instead, at the point where their results differ
"phrase": the phrase of the description that decides this point, and what it asks for
{END}"""
PROGLONG = f"""Compare both programs with the description, phrase by phrase. A program is not correct if it breaks something that the description says: what is computed or counted, which items, which order, which format, a special case.
{OPEN_P}
{SAME}

The programs were run, so the results above are certain: do not work out the calls again. First say in one or two sentences what program A does and what program B does instead at the point where their results differ. Then quote the phrases of the description that decide this point and settle each of them once.

{END}"""
def questionP(row, k, order, ids, form=PROG):
    """E260: like "short", but the two programs behind the results are shown. Weakness of E255/E254: the judge works out the calls in its head and makes slips (49 lies between 50 and 100; the product of the distinct values is 900000)."""
    a, b = ("v87", "other") if order == "vo" else ("other", "v87"); t = T9[k]; call = lambda i: row["entry_point"] + re.sub(r",\s*\)$", ")", row["inputs"][int(i)].strip())
    d = sorted(sorted(t["v87"], key=lambda i: (len(row["inputs"][int(i)]) + len(short9(t[a][i])) + len(short9(t[b][i])), int(i)))[:2], key=int)
    lines = "\n".join(f"{short9(call(i))}\n  Program A returns: {short9(t[a][i])}\n  Program B returns: {short9(t[b][i])}" for i in d)
    return "\n\n".join([row["prompt"].split("\n\nIt will be called")[0].rstrip(), "Two programs were written for this description.\n\nProgram A:\n```python\n" + bare(t["code"][a]) + "\n```\n\nProgram B:\n```python\n" + bare(t["code"][b]) + "\n```", "They return different results, for example:\n\n" + lines] + ([block2(ids)] if ids else []) + [form.replace(OPEN_P, OPEN_P_RULES) if ids else form])
def rows9(kind, n=2):
    F9 = choices() if kind not in ("short", "prog", "proglong") else None; out = {"test": [], "lab": []}
    for k in P9:
        s, t, _ = k.split("|")
        if s == "test" and LM9["test"][t] >= LM9["cut"]: continue
        for order in ("vo", "ov"): out["test" if s == "test" else "lab"].append({"id": f"{k}|{order}", "n": n, "messages": [{"role": "user", "content": questionP(row_of(s, t), k, order, F9[s, t] if F9 else None, PROGLONG if "long" in kind else PROG) if kind.startswith("prog") else question9(row_of(s, t), k, order, F9[s, t] if F9 else None, "long" if kind == "long" else "short")}]})
    return out
if __name__ == "__main__":
    for part, L in rows9(KIND9).items(): (H9 / f"{KIND9}_{part}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in L)); print(KIND9, part, len(L), "questions, longest", max(len(r["messages"][0]["content"]) for r in L)); x = L[0]["messages"][0]["content"] if part == "test" else ""; print(x)
