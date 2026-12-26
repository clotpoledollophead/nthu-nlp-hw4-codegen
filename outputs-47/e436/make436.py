"""E436: solved tasks from the same kind of source in front of Coder-7B's continuations. The collection was put together from different sources, and every source has its own habits (names of parameters, form of the result). The solved tasks in
front were so far the most similar ones (E426) or random ones (E430). Here they are random ones whose header has the same style as the task's header:
  test    = a parameter begins with "test_",     python = the sentence says "python function" or the function's name has a capital letter,     other = all the rest.
Five fixed sets of eight per style, eight programs per set, forms header and page of E426. The style is read off by the same three lines for every task. Solved tasks as in E426: train/dev with their reference programs, test tasks with an exact description with the
program behind our own answer; never the task itself, no reference answer of the test. ids raw|SET|MODE|TASK. Usage: make436.py -> in_same_header.jsonl, in_same_page.jsonl. Generative AI usage: written with help from Claude."""
import importlib.util, json, os
from collections import Counter
H36 = os.path.dirname(os.path.abspath(__file__)); O36 = os.path.dirname(H36)
spec = importlib.util.spec_from_file_location("make430", f"{O36}/e430/make430.py"); M30 = importlib.util.module_from_spec(spec); spec.loader.exec_module(M30); E = M30.E; ROW, CASES, sig, number = E.ROW, E.CASES, E.sig, E.number
def style(t, text):
    s = sig(ROW[t]); name, _, args = s.partition("(")
    if any(a.strip().startswith("test_") for a in args.rstrip(")").split(",")): return "test"
    return "python" if "python function" in text.lower() or name != name.lower() else "other"
JOBS = [("orig", t, E.clean_(ROW[t]["prompt"])) for t in sorted(M30.LAB30["orig"], key=number)] + [("test", t, E.clean_(ROW[t]["prompt"])) for t in sorted((t for t in E.own if E.own[t]), key=number)] + [("short2", t, E.SHORT[t]) for t in sorted(E.KEPT, key=number)]
STOP = {"header": ["\n# Python3 program", "\n# Driver", "\nif __name__", "\nprint("], "page": ["\n```"]}; FORM = {"header": E.header_form, "page": E.page_form}
if __name__ == "__main__":
    KIND = {k: style(k[1], CASES[k][0]) for k in CASES}; GROUP = {s: [k for k in M30.ALL if KIND[k] == s] for s in ("test", "python", "other")}
    print("solved tasks:", {s: len(x) for s, x in GROUP.items()}, "| tasks:", {m: dict(Counter(style(t, x) for s, t, x in JOBS if s == m)) for m in ("orig", "test", "short2")})
    for i, form in enumerate(FORM):
        S = {s: M30.sets(GROUP[s], 5, 8, 4360 + 10 * i + j) for j, s in enumerate(GROUP)}
        L = [{"id": f"raw|{j}|{m}|{t}", "prefix": FORM[form](t, x, M30.without(S[style(t, x)][j], t, 8)), "stop": STOP[form]} for j in range(5) for m, t, x in JOBS]
        for r, x in zip(L, [x for j in range(5) for m, t, x in JOBS]):
            _, _, m, t = r["id"].split("|"); full = E.clean_(ROW[t]["prompt"]); assert m != "short2" or full == E.SHORT[t] or full not in r["prefix"], r["id"]; assert all(k[1] != t for k in M30.without(S[style(t, x)][int(r["id"].split("|")[1])], t, 8)), r["id"]
        open(f"{H36}/in_same_{form}.jsonl", "w").write("".join(json.dumps(x) + "\n" for x in L)); print(form, len(L), "prompts, longest", max(len(x["prefix"]) for x in L), "characters")
