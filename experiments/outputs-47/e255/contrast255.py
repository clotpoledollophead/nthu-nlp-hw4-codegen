"""E255 (idea of SpecFix, arXiv 2505.07270, without its example results): the model that writes the notes sees how our own programs disagree. For every task whose programs return different results it gets the
description, the rule cards chosen for it (E257) and up to four of these results in their true Python form (typed255.py), decides which one the description asks for and writes one or two notes that settle the difference. Description and signature stay unchanged.
The same prompt for every task; the order of the results is rotated over the four samples. Two uses: (1) the pick itself (a judge over all results at once), (2) the notes for a second round of programs.
Usage: contrast255.py ask                       -> in_labelled.jsonl (both wordings), in_test.jsonl
       contrast255.py pick ANSWERS.jsonl ...    -> accuracy of the picks on the labelled tasks and the reading list
       contrast255.py solve OUT NAME ANSWERS... -> prompts for Coder-7B with the notes (10 programs per note sheet). Written with Claude."""
import os, sys; ARG5 = sys.argv[1:]; sys.argv = [sys.argv[0], "none"]; sys.path[:0] = ["../e253", "../e252", "../e251", "../e216", "../e213"]
from notes253 import *
H5 = Path(__file__).resolve().parent; W5 = {"c7": 1, "q3first": 10, "q3": 10, "q35": 10}
cut5 = lambda s, n=230: s if len(s) <= n else s[:n * 2 // 3] + " ... " + s[-n // 3:]
def groups(m):
    """The answer of V87's vote first, then the other results with at least one program of a reasoning model or 10% of Coder-7B's programs, by weight; at most four."""
    a = V.answer(m); S = {}
    for n, w in W5.items():
        for o in m[n]:
            if o and not V.none(o) and a and len(o) == len(a): r = S.setdefault(V.K(o), {"o": o, "w": 0, "r": 0, "c": 0}); r["w"] += w; r["r"] += n != "c7"; r["c"] += n == "c7"
    if not a: return []
    rest = sorted((r for k, r in S.items() if k != V.K(a) and (r["r"] or r["c"] >= 0.1 * len(m["c7"]))), key=lambda r: -r["w"]); return [a] + [r["o"] for r in rest[:3]]
def pool_of(tag, t): return POOL[t] if tag == "orig" else V.VAL[t] if tag == "style" else V.TEST[t]
def shown_ids(row, G):
    """Up to three calls on which the results differ: the ones that separate the most results, then the shortest."""
    n = min(map(len, G)); kinds = lambda i: len({V.K([o[i]]) for o in G}); return sorted(sorted((i for i in range(n) if kinds(i) > 1), key=lambda i: (-kinds(i), len(row["inputs"][i]) + sum(len(repr(o[i])) for o in G)))[:3])
TYPED5 = json.load(open(H5 / "typed255.json")) if (H5 / "typed255.json").exists() else {}  # typed255.py: true Python form of the results
def shown5(row, G, name=None):
    true = lambda i, o: TYPED5.get(name, {}).get(str(i), {}).get(V.K(o), repr(o[i])); call = lambda i: cut5(row["entry_point"] + re.sub(r",\s*\)$", ")", row["inputs"][i].strip()), 300)
    return "\n".join(call(i) + "".join(f"\n  Result {j + 1}: {cut5(true(i, o))}" for j, o in enumerate(G)) for i in shown_ids(row, G))
ASK5 = """{task}

Several programs were written from this description alone. They return different results:

{results}

So a phrase of the description was misread or overlooked by some of them. Only the values and their arrangement matter here: a tuple counts the same as a list with the same items, and a set the same as the sorted list of its items.

{cards}

Find the phrases on which the difference depends. Work out from the description, and from the rules where they apply, which of these results it asks for; it can also be none of them. Then write one or two notes for programmers who will see only the description and your notes, so that all of them return what the description asks for. A note explains a phrase of the description in general words. It does not contradict the description, adds no demand that is not in it, and mentions neither these results nor values from the calls.

Keep the analysis short (at most 200 words). End your answer in this form:
Result: number of the right result, or none
Notes:
- "phrase from the description": what it means"""
NEED5 = r"(?im)^\W*result\W*\s*(?:\d|none)[\s\S]*notes\W*\n\s*[-*•]"
def ask5(row, G, name, cards): return [{"role": "user", "content": ASK5.replace("{task}", row["prompt"].rstrip()).replace("{results}", shown5(row, G, name)).replace("{cards}", cards)}]
def turned(G, j): j %= len(G); return G[j:] + G[:j]
def picked(text, G, j):
    m = re.findall(r"(?im)^\W*result\W*\s*(\d|none)\b", text); k = m[-1] if m else None; return turned(G, j)[int(k) - 1] if k and k.isdigit() and 1 <= int(k) <= len(G) else None
def every():
    many = lambda m: len(groups(m)) > 1
    for tag, ids in (("orig", LAB), ("style", LAB), ("test", list(V.TEST))):
        for t in ids:
            if many(pool_of(tag, t)): yield tag, t
if __name__ == "__main__" and ARG5[0] == "ask":
    sys.path.insert(0, "../e257"); import make257 as M57; F5 = M57.choices()  # the rule cards that the model chose for this description (E257)
    rows = [{"id": f"{tag}|{t}|{j}", "messages": ask5(row_of(tag, t), turned(groups(pool_of(tag, t)), j), f"{tag}|{t}", M57.block2(F5[tag, t])), "n": 1, "need": NEED5, "close": "\n\nResult:"} for tag, t in every() for j in range(4)]
    for name, f in (("in_labelled", lambda r: not r["id"].startswith("test")), ("in_test", lambda r: r["id"].startswith("test"))): L = [r for r in rows if f(r)]; (H5 / f"{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in L)); print(name, len(L) // 4, "tasks,", len(L), "questions, longest", max(len(r["messages"][0]["content"]) for r in L), "characters")
    print(next(r for r in rows if r["id"] == "test|MBPP/709|0")["messages"][0]["content"][:1500])
if __name__ == "__main__" and ARG5[0] == "pick":
    KEY5 = {**json.load(open(O / "e248/key248.json")), **json.load(open(O / "e248/key248b.json"))}; VD5 = {**json.load(open(O / "e248/verdict248.json")), **json.load(open(O / "e248/verdict248b.json"))}; TB5 = json.load(open(O / "e214/tb.jsonl.options.json")); FIT = {t: {V.K(TB5[t]["options"][KEY5[t][j - 1]]) for j in VD5[t[5:]]} for t in KEY5}
    A = {}; none5 = Counter()
    for p in ARG5[1:]:
        for r in map(json.loads, open(p)):
            tag, t, j = r["id"].split("|"); G = groups(pool_of(tag, t))
            for x in r["texts"]: o = picked(x, G, int(j)); A.setdefault((tag, t), []).append(o); none5[tag, "no pick"] += o is None; none5[tag, "all"] += 1; none5[tag, "closed"] += r.get("closed", 0)
    print(dict(none5)); good = lambda tag, t, o: o is not None and (V.K(o) in FIT.get(t, ()) if tag == "test" else V.K(o) == V.K(REF2[t])); num5 = lambda L: " ".join(sorted((t[5:] for t in L), key=int)) or "-"; OUT = {}
    for tag in ("orig", "style", "test"):
        T = {t: L for (s, t), L in A.items() if s == tag and (tag != "test" or FIT.get(t))}
        if not T: continue
        base = {t for t in T if good(tag, t, V.answer(pool_of(tag, t)))}; can = {t for t in T if any(good(tag, t, o) for o in groups(pool_of(tag, t)))}
        print(f"{'reading list' if tag == 'test' else tag}: {len(T)} disputed tasks, V87 right {len(base)}, a right result is among those shown {len(can)}; single picks right {sum(good(tag, t, o) for t in T for o in T[t]) / max(sum(map(len, T.values())), 1):.1%}")
        for need in (2, 3, 4):
            new = {}
            for t, L in T.items():
                c = Counter(V.K(o) for o in L if o is not None); k, n = c.most_common(1)[0] if c else (None, 0); new[t] = next(o for o in L if o is not None and V.K(o) == k) if n >= need and list(c.values()).count(n) == 1 else V.answer(pool_of(tag, t))
            r = {t for t in T if good(tag, t, new[t])}; print(f"   at least {need} of 4 picks: changes {sum(V.K(new[t]) != V.K(V.answer(pool_of(tag, t))) for t in T)}, right {len(base)} -> {len(r)}: better {num5(r - base)} | worse {num5(base - r)}"); OUT[f"{tag}|{need}"] = {t: o for t, o in new.items() if V.K(o) != V.K(V.answer(pool_of(tag, t)))}
    json.dump(OUT, open(H5 / "changes255.json", "w"))
if __name__ == "__main__" and ARG5[0] == "solve":
    rows = []; empty = 0
    for p in ARG5[3:]:
        for r in map(json.loads, open(p)):
            tag, t, j = r["id"].split("|")
            for x in r["texts"]: notes = read_notes(x, row_of(tag, t)); empty += not notes; rows.append({"id": f"{ARG5[2]}|{tag}|{t}|{j}", "prompt": coder3(row_of(tag, t), notes), "n": 10, "notes": notes})
    (H5 / ARG5[1]).write_text("".join(json.dumps(r) + "\n" for r in rows)); print(len(rows), "prompts, without a note", empty)
