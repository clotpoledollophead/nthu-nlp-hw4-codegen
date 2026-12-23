"""E252 (user's idea: what the old wording rules did, as prompt instructions for the rewording model). The rewording prompt of E251 (16 train/dev pairs) gets a block of general rules, the same text for every description:
  RA = rules written by hand from the train/dev pairs (each one holds for at least two train/dev tasks) plus the general reading guide of E216; no phrase of a single test description,
  RB = rules that Qwen3.5-9B writes itself after reading the train/dev tasks with the authors' results and the wrong results of misreadings. Made in 4 folds, so that the rules for a labelled task never come
       from the task itself; for the test from all 128 tasks. Four rule lists per fold, one for each of the four rewordings.
Usage: prep252.py rules  -> rules_ask.jsonl (5 prompts);  prep252.py prompts [own] -> in_rules.jsonl (labelled tasks) or in_rules_own.jsonl (test tasks in the own wording);  prep252.py split q35|q3 -> ../e251/{lab,own}_{RA,RB}_MODEL.jsonl;  prep252.py direct FILE -> adds
prompts to FILE in which Coder-7B gets the rules itself (in its system message) with the unchanged short description. Written with Claude."""
import sys; ARGS = sys.argv[1:]; sys.argv = sys.argv[:1]; sys.path[:0] = ["../e251", "../e216", "../e213"]
from prep251 import *
import schemes213 as V
from collections import Counter
H2 = Path(__file__).resolve().parent; POOL = json.load(open(O / "e221/pool221.json")); REF2 = {t: json.loads(v) if isinstance(v, str) else v for t, v in json.load(open(O / "e209/ref.json")).items()}
LAB = sorted(V.VAL, key=lambda t: int(t[5:])); FOLD = {t: i % 4 for i, t in enumerate(LAB)}
RULES_A = [  # general reading rules; count252.py shows how many descriptions each one touches (every one at least three)
    # what is returned
    "\"Check\", \"whether\", \"matches\" and \"... or not\" return True or False. If the sentence names the possible answers, the word that applies is returned as text, with a capital first letter unless the sentence quotes it otherwise.",
    "\"Count\", \"number of\", \"sum\", \"length\" and \"size\" return one number. \"Count ... for each ...\" gives a number for each of them, not the counted things.",
    "A plural (numbers, words, pairs, (a,b) tuples) returns the list of all of them, even if there is only one. The things themselves are returned, not their positions, unless an index or position is asked for.",
    "The longest, largest or maximum subsequence, subset or sublist: usually its length, size or sum is returned as a number. The part itself is returned only if the sentence asks for the list or string itself.",
    "If the sentence speaks of changing something (sort, move, remove, replace, swap, reverse), the changed copy is returned. Nothing is trimmed, converted, sorted, rounded or left out unless the sentence says so.",
    "The function always does something. A reading in which it would hand back its argument unchanged, or in which a yes/no function would give the same answer for all of the calls, is wrong.",
    # several collections
    "Adding, joining or merging two collections puts the items of the added one, one by one and in their order, behind the items of the other. A dictionary or a single string or number is added as one item.",
    "An operation on several lists or tuples, or on corresponding or similar positions, works position by position: first items together, second items together, and so on. A list of tuples stays a list of tuples of the same shape.",
    "\"Each\", \"every\", \"individually\" and \"using map\" or \"lambda\" give one result per item, in the order of the items; the items are not joined.",
    "If the sentence does not say which one, which position or which direction is meant (one of two, either, any, another), every choice is allowed.",
    # search, pairs, parts
    "A search that asks for the match and its position returns the matched text, its start index and its end index (the index after the last character), for the first match.",
    "Pairs are unordered pairs of positions: every pair of positions counts once, also when the values are equal. Adjacent or consecutive items give one result per neighbouring pair, one fewer than there are items.",
    "A sublist or subarray is a contiguous part. Hits are listed in the order in which they occur. If duplicates are kept, equal results are listed as often as they arise.",
    "Things that are described by what separates them (such as comma-separated values) are the parts that you get by splitting the text there, as strings.",
    # numbers
    "A range \"between a and b\", \"from a to b\", \"within\" or \"up to n\" includes both ends. Minimal and maximal values that are given as limits are themselves allowed.",
    "The k-th item and a given position count from 1. The n-th column and the index of an item in a list or string count from 0; the index of a number in a mathematical sequence counts from 1.",
    "A number of operations (swaps, steps, additions, rotations, moves) counts the operations themselves, not the items or terms; it is 0 if nothing has to be done. A process that removes or takes items goes on until nothing is left.",
    "An order that the sentence names is followed exactly. Otherwise sorting is ascending, and the n largest or most expensive ones come largest first. Texts that contain numbers become numbers when they are sorted numerically.",
    "Quotients, averages, areas and other real results are not rounded unless the sentence asks for it. A division returns a float. \"Unique\" or \"non-repeated\" numbers are the distinct values, each taken once.",
    "A named kind of number, sequence, sieve or formula is meant in its standard mathematical definition. If you know this definition for certain, write it out in words.",
    "A letter in the sentence (k, n, x) is the argument with that name. See from the calls whether it is a value that is compared or a number of items.",
    # form and special cases
    "A format that is written with names or brackets is literal, with the values in place of the names. \"...\" means that more items follow on the same level, without an inner list.",
    "If the sentence lists the arguments, the calls pass them in that order, whatever the parameters are called. \"String representation\" means str() of a plain list, tuple, dictionary or set. A type word before the result (string tuples, integer list) is the type of its items.",
    "A phrase about a special argument or case (empty, single, standalone, none, impossible) is a case of its own with its own result, also when the argument itself is of that kind.",
    "Every phrase of the sentence has an effect on the result. Never drop one; if a phrase seems superfluous, say what it changes.",
]
HEAD2 = """Rules that hold for this whole collection (use the ones that apply to the description):
"""
def block(rules): return HEAD2 + "\n".join(f"{i + 1}. {r}" for i, r in enumerate(rules))
def misread(t):
    """The most frequent wrong result of Coder-7B on the short description (at least 15% of its programs), else a wrong one of the reasoning models; shown for the first call where it differs."""
    ref = REF2[t]; wrong = lambda L: Counter(V.K(o) for o in L if o and not V.none(o) and V.K(o) != V.K(ref))
    c = wrong(POOL[t]["c7"]); best = c.most_common(1)[0] if c else None
    if not best or best[1] < 6: c = wrong(POOL[t]["q3first"] + POOL[t]["q35"]); best = c.most_common(1)[0] if c else None
    if not best: return None
    out = next(o for o in POOL[t]["c7"] + POOL[t]["q3first"] + POOL[t]["q35"] if o and V.K(o) == best[0]); row = ROW[t]
    for i, s in enumerate(row["inputs"]):
        if i < len(out) and i < len(ref) and V.K([out[i]]) != V.K([ref[i]]): return g["shorten"](f"{row['entry_point']}{re.sub(r',\s*\)$', ')', s)} -> {out[i]!r}, but the author's solution returned {ref[i]!r}", 330)
def told(t):
    w = misread(t); return f"[{t[5:]}] Short: {tidy(ROW[t]['prompt'])}\nFunction: {head(ROW[t])}\nThe author's results: {'; '.join(solved_calls(ROW[t], 2)) or calls_of(ROW[t], 2)}\n" + (f"Wrong result of a misreading: {w}\n" if w else "") + f"Exact: {tidy(VAL[t]['prompt'])}"
ASK_RULES = """These are {n} tasks from one collection. Each has the short description, the function, and what the author's own solution returned; the exact description was written later by someone who saw the solution. Where programs that were written from the short description returned something else, one wrong result is shown as well.

{tasks}

The short descriptions of this collection often leave open, or even misstate, what the function returns. Another writer has to turn other short descriptions of the same collection into exact ones, without seeing the author's solution or any result. Write the rules that this writer needs.

- A rule says: when a description says ..., the function returns ... (which value, in which form and order, whether counting starts at 0 or 1, whether both ends of a range belong to it, what happens with equal items, whether something is rounded, special results).
- Look first at the tasks with a wrong result: which word was misread, and what do the other tasks with such a word return?
- Every rule must be supported by at least two of the tasks above. Give their numbers in square brackets at its end, for example [12, 40]. Write no rule about a single task and no rule that another task above contradicts.
- If two readings both occur, say what decides between them.

Write 10 to 15 rules, one per line and numbered, each with at most 40 words, and nothing else."""
def read_rules(text, allowed):
    """The rules of an answer: numbered lines that name at least two of the tasks which were shown. The numbers are removed."""
    out = []
    for line in text.splitlines():
        m = re.match(r"^\s*(?:\*\*)?(?:\d+[.)]|[-*•])\s*(.+)$", line)
        if not m: continue
        cited = {x for b in re.findall(r"\[([\d,;\s]+)\]", m[1]) for x in re.findall(r"\d+", b)}; r = re.sub(r"\s*\[[\d,;\s]+\]", "", m[1]).replace("**", "").strip()
        if len({x for x in cited if "MBPP/" + x in allowed}) >= 2 and 6 <= len(r.split()) <= 70: out.append(r)
    return out[:15]
def with_rules(row, rules):
    m = ask1(row)[0]["content"]; a, b = m.rsplit("\n\nNow write the exact version", 1); return [{"role": "user", "content": a + "\n\n" + block(rules) + "\n\nNow write the exact version" + b.replace("Judge from the examples, and from the results in them,", "Judge from the examples, the results in them and the rules,")}]
def lists():
    """fold (0-3 or 'all') -> the readable rule lists of Qwen3.5-9B, the longest first; always four (repeated if fewer are readable)."""
    out = {}
    for r in map(json.loads, open(H2 / "rules_q35.jsonl")):
        f = r["id"].split("|")[1]; allowed = [t for t in LAB if f == "all" or FOLD[t] != int(f)]; L = sorted((read_rules(x, allowed) for x in r["texts"]), key=len, reverse=True); L = [x for x in L if len(x) >= 5]; out[f] = [L[i % len(L)] for i in range(4)] if L else None
    return out
if __name__ == "__main__":
    if ARGS[0] == "rules":
        rows = []
        for f in (0, 1, 2, 3, "all"):
            ids = [t for t in LAB if f == "all" or FOLD[t] != f]; bad = [t for t in ids if misread(t)]; ids = bad + [t for t in ids if t not in bad]
            rows.append({"id": f"rules|{f}", "n": 4, "messages": [{"role": "user", "content": ASK_RULES.format(n=len(ids), tasks="\n\n".join(map(told, ids)))}]}); print(f, len(ids), "tasks, misread", len(bad), "characters", len(rows[-1]["messages"][0]["content"]))
        (H2 / "rules_ask.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
        if "show" in ARGS: x = rows[0]["messages"][0]["content"]; print(x[:3500]); print("..."); print(x[-1500:])
    if ARGS[0] == "prompts":
        L = lists(); print({k: [len(x) for x in v] if v else None for k, v in L.items()}); json.dump(L, open(H2 / "rules_read.json", "w"), indent=1); rows = []
        for part, tag in ((("own", "test"),) if "own" in ARGS else (("lab", "orig"),)):
            for t in [json.loads(l)["id"].split("|")[1] for l in open(H1 / f"reword_{part}.jsonl")]:
                rows.append({"id": f"RA|{tag}|{t}|all", "messages": with_rules(ROW[t], RULES_A), "n": 4}); mine = L[str(FOLD[t]) if tag == "orig" else "all"]
                if mine: rows += [{"id": f"RB|{tag}|{t}|{j}", "messages": with_rules(ROW[t], mine[j]), "n": 1} for j in range(4)]
        (H2 / ("in_rules_own.jsonl" if "own" in ARGS else "in_rules.jsonl")).write_text("".join(json.dumps(r) + "\n" for r in rows)); print(len(rows), "prompts, longest", max(len(r["messages"][0]["content"]) for r in rows), "characters")
    if ARGS[0] == "split":
        got = {}
        for r in map(json.loads, open(H2 / f"out_rules_{ARGS[1]}.jsonl")): k, tag, t, j = r["id"].split("|"); got.setdefault((k, tag), {}).setdefault(t, []).extend(r["texts"])
        for (k, tag), T in got.items(): (H1 / f"{'lab' if tag == 'orig' else 'own'}_{k}_{ARGS[1]}.jsonl").write_text("".join(json.dumps({"id": f"{tag}|{t}", "texts": x}) + "\n" for t, x in T.items())); print(k, tag, len(T), "tasks,", sum(map(len, T.values())), "rewordings")
    if ARGS[0] == "direct":  # the rules go to the solver instead of the rewording model
        L = json.load(open(H2 / "rules_read.json")); rows = []
        def solver(row, rules): m = g["chat_coder"](row); return [dict(m[0], content=m[0]["content"] + "\n\nHow the descriptions of this collection are meant:\n" + "\n".join(f"{i + 1}. {r}" for i, r in enumerate(rules)))] + m[1:]
        for t in [json.loads(l)["id"].split("|")[1] for l in open(H1 / "reword_lab.jsonl")]:
            rows.append({"id": f"directRA|orig|{t}|0", "prompt": solver(ROW[t], RULES_A), "n": 40})
            if L[str(FOLD[t])]: rows += [{"id": f"directRB|orig|{t}|{j}", "prompt": solver(ROW[t], L[str(FOLD[t])][j]), "n": 10} for j in range(4)]
        open(ARGS[1], "a").write("".join(json.dumps(r) + "\n" for r in rows)); print(len(rows), "prompts with the rules for the solver added")
