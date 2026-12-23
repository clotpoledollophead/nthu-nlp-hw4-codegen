"""E271 (the user's idea: one of the three models rewords the descriptions; the old rules become prompts): only descriptions on which the programs disagree are reworded, and only with the rule cards that E268 chose from the
difference between the results. Difference to E252: there the rules are chosen from the description alone (or all 25 are shown). Qwen3.5-9B writes the description again so that it says in plain words what the chosen rules
mean for it, everything else stays; then Coder-7B writes 40 programs with its usual prompt (4 rewordings x 10). Reason: rules inside the prompt of the 7B pull it away from the standard solution, an exact sentence does not.
The same text for every description; both labelled wordings and the rewritten test half. A rewording that loses a number or a quoted text of the description is not used (general check of the form).
Usage: reword271.py ask -> reword_in.jsonl;   reword271.py solve reword_q35.jsonl -> solve_in.jsonl;   reword271.py read solved.jsonl -> r271_test.jsonl, r271_lab.jsonl (signal for each pair: share of the programs
with the other result minus share with V87's) and the majorities. Written with Claude."""
import os, sys; ARGR = [os.path.abspath(a) if a.endswith(".jsonl") else a for a in sys.argv[1:]]; sys.argv = [sys.argv[0], "none"]; HR = os.path.dirname(os.path.abspath(__file__)); H8R = os.path.join(HR, "../e268"); os.chdir(H8R); sys.path.insert(0, H8R)
from ask268 import *
from collections import defaultdict
SHOW = """Several programmers wrote a function from the description below, and their programs do not agree: some of them misread it. The rules say how such phrases are meant in this collection of tasks. Write the description again so that nobody can misread it: say in plain words what the rules mean for this description, at the place where the phrase stands.

- Keep everything else word for word: every value, name, format, order and condition stays, and nothing is added that neither the description nor a rule says.
- A rule that does not fit this description is left out.
- Do not explain how to compute the result and do not mention the values of the calls.

Two examples:
Description: Write a function to count the years between two given years that are divisible by the given number.
Rule: a range "between a and b" includes both ends.
Exact: Write a function to count the years from the first given year up to and including the second given year that are divisible by the given number.

Description: Write a function to replace the k-th word of a sentence by the given word.
Rule: the k-th item counts from 1.
Exact: Write a function to replace the k-th word of a sentence (k = 1 is the first word) by the given word and return the changed sentence.

Now this one.
Description: {d}
Function: {f}
Calls: {c}
{rules}

End your answer with one line that starts with "Exact:" and contains only the new sentence, beginning with "Write a"."""
def text_of(row): return " ".join(row["prompt"].split("\n\nImplement")[0].split())
def cards_of():
    CH8, n = json.load(open(f"{H8R}/cards268.json")), defaultdict(Counter)
    for k, ids in CH8.items(): n["|".join(k.split("|")[:2])].update(ids)
    return {t: [i for i, _ in c.most_common(3)] for t, c in n.items() if c}
def exact(text):
    m = re.findall(r"(?im)^\W*Exact\W*:\W*(Write a.+?)\s*$", text); d = re.sub(r'[*`]+$', "", m[-1]).strip() if m else None; return d if d and 5 <= len(d.split()) <= 110 else None
def keeps(d, old): return all(x in d for x in re.findall(r"\d+(?:\.\d+)?|'[^' ][^']*'|\"[^\"]+\"", old))
with_description = lambda row, d: dict(row, prompt=d + "\n\nImplement" + row["prompt"].partition("\n\nImplement")[2])
def signature(row): return row["prompt"].split("def ")[-1].split("\n")[0].strip().rstrip(":")
def rewordings(path):
    """task -> list of (reworded description or None, answer)"""
    return {r["id"]: [((d if d and keeps(d, text_of(row_of(*r["id"].split("|")))) else None), x) for x in r["texts"] for d in [exact(x)]] for r in map(json.loads, open(path))}
if __name__ == "__main__" and ARGR[0] == "ask":
    rows = []
    for wt, ids in cards_of().items():
        w, t = wt.split("|")
        if w == "test" and LM9["test"][t] >= LM9["cut"]: continue
        row = row_of(w, t); calls = "; ".join(short9(row["entry_point"] + re.sub(r",\s*\)$", ")", s.strip()), 160) for s in row["inputs"][:3]); rows.append({"id": wt, "n": 4, "messages": [{"role": "user", "content": SHOW.format(d=text_of(row), f=signature(row), c=calls, rules="\n".join(f"Rule: {C6[i][1]} Example: {C6[i][2]}" for i in ids))}]})
    open(f"{HR}/reword_in.jsonl", "w").write("".join(json.dumps(r) + "\n" for r in rows)); print(len(rows), "descriptions:", dict(Counter(r["id"].split("|")[0] for r in rows))); print(next(r for r in rows if r["id"].startswith("orig"))["messages"][0]["content"])
if __name__ == "__main__" and ARGR[0] == "solve":
    rows, n = [], Counter()
    for wt, L in rewordings(ARGR[1]).items():
        w, t = wt.split("|"); row = row_of(w, t)
        for j, (d, x) in enumerate(L): n["used" if d else "lost a value" if exact(x) else "no sentence"] += 1; n["unchanged"] += bool(d) and d.lower() == text_of(row).lower(); rows.append({"id": f"{wt}|{j}", "prompt": g["chat_coder"](with_description(row, d) if d else row), "n": 10})
    open(f"{HR}/solve_in.jsonl", "w").write("".join(json.dumps(r) + "\n" for r in rows)); print(len(rows), "prompts,", dict(n))
if __name__ == "__main__" and ARGR[0] == "read":
    store = f"{HR}/outs271.json"; D = json.load(open(store)) if os.path.exists(store) else {}; new = [r for r in map(json.loads, open(ARGR[1])) if r["id"] not in D]
    for r, o in zip(new, g["sandbox_pool"].map(lambda r: [g["collect_outputs"](row_of(*r["id"].split("|")[:2]), c) if (c := g["clean_code"](x, row_of(*r["id"].split("|")[:2]))) else [] for x in r["texts"]], new)): D[r["id"]] = o
    json.dump(D, open(store, "w")); from eval248 import V
    S = defaultdict(list)
    for k, o in D.items(): S["|".join(k.split("|")[:2])].extend(o)
    share = {t: {k: n / len(L) for k, n in Counter(V.K(o) for o in L if o and not V.none(o)).items()} for t, L in S.items()}; json.dump(share, open(f"{HR}/share271.json", "w"))
    for part in ("test", "lab"):
        with open(f"{HR}/r271_{part}.jsonl", "w") as f:
            for k, p in P9.items():
                w, t, _ = k.split("|"); d = share.get(f"{w}|{t}")
                if d is None or (w == "test") != (part == "test"): continue
                s = d.get(V.K(p["other"]), 0) - d.get(V.K(p["v87"]), 0); f.write(json.dumps({"id": f"{k}|vo", "p": [{"a": (1 + s) / 2, "b": (1 - s) / 2, "both": 0, "neither": 0}]}) + "\n")
    print(len(share), "tasks,", sum(map(len, S.values())), "programs")
