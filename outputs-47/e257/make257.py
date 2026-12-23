"""E257: the model chooses at most three single-case rule cards (cards257.py) for every description, and only these stand in the prompt of the models that write the programs. The description itself stays word for word
as it is; cards, question and prompts are the same for every task.
Usage: make257.py sheets             -> sheet_in.jsonl (yes/no sheets, sheet257.py; since 12-24 00:05 the way of choosing: 23 of 23 known cards against 15 of 23 with one question)
       make257.py select             -> select_in.jsonl (labelled tasks in both wordings, all test tasks; 4 answers each)
       make257.py choice FILE ...    -> how good the choice is on the labelled tasks with a known card, how often each card is chosen
       make257.py solve FILE ...     -> solve_in.jsonl for Coder-7B (40 programs per task), from the choices in FILE ... (mean of all given models)
       make257.py think FILE ...     -> think_in.jsonl for the reasoning models: second answers for the disputed tasks, with five similar solved tasks (prompt E of E216) and the cards
       make257.py eval SOLVED ...    -> majority of Coder-7B's 40 programs with and without the cards. Written with Claude."""
import os, sys; ARG8 = sys.argv[1:]; sys.argv = [sys.argv[0], "none"]; sys.path[:0] = ["../e253", "../e252", "../e251", "../e216", "../e213"]
from notes253 import *
from cards257 import *
import common216 as C6
H8 = Path(__file__).resolve().parent; BEHIND = {"MBPP/" + t for t in "750 747 773 607 589 728 616 610 749 573 722 618 608 625 632 611 720 741 766 767 805 808 772 645 624".split()}  # labelled tasks behind the examples; left out of the labelled score
def frequencies(files):
    """(tag, task) -> card number -> share of the answers that name it (mean of the models); also the share of unreadable answers."""
    S = []; bad = Counter()
    for f in files:
        M = {}
        for r in map(json.loads, open(H8 / f)):
            L = [read_choice(x) for x in r["texts"]]; bad[f] += sum(x is None for x in L); bad[f + " all"] += len(L); L = [x or [] for x in L]; M[tuple(r["id"].split("|"))] = {i: sum(i in x for x in L) / len(L) for i in {i for x in L for i in x}}
        S.append(M)
    keys = set.intersection(*map(set, S)); return {k: {i: sum(m[k].get(i, 0) for m in S) / len(S) for i in {i for m in S for i in m[k]}} for k in keys}, bad
def best_files(files=("select_q35.jsonl", "select_q3.jsonl")):
    """The choice (one model or the mean of both) that names the known card for the most labelled tasks; ties go to the earlier one."""
    names = [n for n, *_ in C2]; tries = [[f] for f in files] + [list(files)]; score = []
    for fs in tries: F, _ = frequencies(fs); score.append(sum(names.index(n) in chosen(F[tag, "MBPP/" + t]) for tag in ("orig", "style") for t, n in FIT2.items() if (tag, "MBPP/" + t) in F))
    print("fitting card chosen:", {" + ".join(fs): x for fs, x in zip(tries, score)}); return tries[score.index(max(score))]
def chosen(freq, most=3, low=0.375): return sorted(sorted((i for i in freq if freq[i] >= low), key=lambda i: (-freq[i], i))[:most])
def with_cards(row, ids): d, _, rest = row["prompt"].partition("\n\nImplement"); return dict(row, prompt=d + "\n\n" + block2(ids) + "\n\nImplement" + rest)
def coder8(row, ids): m = g["chat_coder"](row); return m[:-1] + [{"role": "user", "content": g["with_calls"](with_cards(row, ids))}]
FIRM = "The description contains no mistakes. Where one of these rules applies to it, follow the rule, even if another reading is more usual."  # added 12-24 00:20, before any answer: reasoning models tend to replace a stated condition by the usual one; such a hint gave Qwen3-32B about +12 points (arXiv 2505.17225)
def thinker8(row, ids): return [{"role": "user", "content": "\n\n".join([g["with_calls"](row), C6.examples(row, 5), block2(ids) + "\n" + FIRM, g["QWEN3_TASK"].format(entry=row["entry_point"])])}]
KEY8 = {**json.load(open(O / "e248/key248.json")), **json.load(open(O / "e248/key248b.json"))}
SHEET2 = """Programmers write a function from its description alone. Some phrases of such descriptions are easily misread. Here are rules that say what such phrases mean in this collection of descriptions:

{rules}

Now a description:

{sheet}

Go through the rules one by one. For every rule: does a word or phrase of this description fall under it, so that the rule decides what the function returns? Write one line per rule, its number and then yes or no, for all {n} rules, and nothing else, like this:
1. no
2. no"""
def sheet_rows(ids):
    """Two sheets per description: the cards in normal and in reversed order."""
    for k, t in ids:
        for name, order in (("a", list(range(len(C2)))), ("b", list(range(len(C2)))[::-1])):
            rules = "\n".join(f"{n + 1}. {C2[i][0].capitalize()}: {C2[i][1]}" for n, i in enumerate(order)); yield {"id": f"{k}|{t}|{name}", "order": order, "messages": [{"role": "user", "content": SHEET2.replace("{rules}", rules).replace("{n}", str(len(C2))).replace("{sheet}", sheet(row_of(k, t)))}]}
def lifts(file):
    """(tag, task) -> card -> (log-odds of "yes" minus the card's average over all descriptions, probability of "yes"), both as means of the two sheets; also the number of unreadable sheets."""
    import math; P = {}; bad = 0; lo = lambda p: math.log(max(p, 1e-4) / max(1 - p, 1e-4))
    for r in map(json.loads, open(H8 / file)):
        k, t, n = r["id"].split("|"); bad += r["p"] is None
        if r["p"]: P.setdefault(n, {})[k, t] = {int(i): v for i, v in r["p"].items()}
    M = {n: {i: sum(lo(p[i]) for p in T.values()) / len(T) for i in range(len(C2))} for n, T in P.items()}; keys = {k for T in P.values() for k in T}; own = lambda k: [n for n, T in P.items() if k in T]
    return {k: {i: (sum(lo(P[n][k][i]) - M[n][i] for n in own(k)) / len(own(k)), sum(P[n][k][i] for n in own(k)) / len(own(k))) for i in range(len(C2))} for k in keys}, bad
LIMIT = 3.0; LOW = 0.25; MOST = 3  # LOW was 0.1 until 12-24 00:23 (used for Coder-7B's run): on labelled tasks its cards below 0.25 cost 13-18 points of right programs, those above gained 2-5; a card is shown if it fits this description clearly better than an average one (log-odds + 3) and has a probability of at least 0.1; at most three; fixed 12-24 00:10 from the labelled sheets, before any program
SURE = 0.4; EXTRA = 2  # added 12-24 00:18, before any result with cards: up to two more cards that the model simply says "yes" to (rare but fitting ones like "special case" were lost behind the average)
def by_lift(L, most=MOST, low=LIMIT, least=LOW, sure=SURE, extra=EXTRA):
    top = sorted((i for i in L if L[i][0] >= low and L[i][1] >= least), key=lambda i: -L[i][0])[:most]
    return sorted(top + sorted((i for i in L if L[i][1] >= sure and i not in top), key=lambda i: -L[i][1])[:extra])
def hits(CH): names = [n for n, *_ in C2]; return sum(names.index(n) in CH[tag, "MBPP/" + t] for tag in ("orig", "style") for t, n in FIT2.items() if (tag, "MBPP/" + t) in CH)
def choices(quiet=False):
    """{(tag, task): chosen cards}, from the way of choosing that names the known card for the most labelled tasks: one question (select_q3) or the yes/no sheets (sheet_q35)."""
    ways = {}
    if (H8 / "select_q3.jsonl").exists(): F = frequencies(["select_q3.jsonl"])[0]; ways["one question, Qwen3-8B"] = {k: chosen(v) for k, v in F.items()}
    if (H8 / "sheet_q35.jsonl").exists(): ways["yes/no sheets, Qwen3.5-9B"] = {k: by_lift(v) for k, v in lifts("sheet_q35.jsonl")[0].items()}
    best = max(ways, key=lambda w: hits(ways[w]))
    if not quiet: print("fitting card chosen:", {w: hits(c) for w, c in ways.items()}, "->", best)
    from collections import defaultdict
    return defaultdict(list, ways[best])  # a description without a readable sheet gets only the two general rules
if __name__ == "__main__" and ARG8[0] == "sheets":
    two = lambda m: len({V.K(o) for k in ("c7", "q3first", "q3", "q35") for o in m[k] if o and not V.none(o)}) >= 2; ids = [("orig", t) for t in LAB] + [("style", t) for t in LAB] + [("test", t) for t in sorted(V.TEST, key=lambda t: (not (two(V.TEST[t]) or t in KNOWN), int(t[5:])))]
    rows = list(sheet_rows(ids)); (H8 / "sheet_in.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows)); print(len(rows), "sheets, longest", max(len(r["messages"][0]["content"]) for r in rows), "characters")
if __name__ == "__main__" and ARG8[0] == "select":
    ids = [("orig", t) for t in LAB] + [("style", t) for t in LAB] + [("test", t) for t in V.TEST]; rows = [{"id": f"{k}|{t}", "n": 4, "messages": [{"role": "user", "content": SELECT2.replace("{sheet}", sheet(row_of(k, t)))}]} for k, t in ids]
    (H8 / "select_in.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows)); print(len(rows), "questions, longest", max(len(r["messages"][0]["content"]) for r in rows)); print(rows[0]["messages"][0]["content"][-1100:])
if __name__ == "__main__" and ARG8[0] == "choice":
    names = [n for n, *_ in C2]
    for files in [[f] for f in ARG8[1:]] + ([ARG8[1:]] if len(ARG8) > 2 else []):
        F, bad = frequencies(files); print("==", " + ".join(files), "| unreadable", {k: v for k, v in bad.items()})
        for tag in ("orig", "style"):
            hit = {t: names.index(n) in chosen(F[tag, "MBPP/" + t]) for t, n in FIT2.items() if (tag, "MBPP/" + t) in F}; print(f"   {tag}: the fitting card is among the chosen ones for {sum(hit.values())} of {len(hit)}; not for", " ".join(t for t, h in hit.items() if not h))
        n = Counter(len(chosen(s)) for s in F.values()); print("   cards per description", dict(sorted(n.items()))); c = Counter(names[i] for s in F.values() for i in chosen(s)); print("   how often:", ", ".join(f"{k} {v}" for k, v in c.most_common()))
        for k in [("test", t) for t in KNOWN]: print("     ", k[1][5:], tidy(row_of(*k)["prompt"])[:120].replace("\n", " "), "|", ", ".join(f"{names[i]} {F[k][i]:.2f}" for i in chosen(F[k])))
if __name__ == "__main__" and ARG8[0] == "solve":
    CH = choices(); ids = [("orig", t) for t in LAB] + [("style", t) for t in LAB] + [("test", t) for t in sorted(set(KEY8) | set(KNOWN), key=lambda t: int(t[5:]))]
    rows = [{"id": f"C2|{k}|{t}|0", "prompt": coder8(row_of(k, t), CH[k, t]), "n": 40} for k, t in ids]; (H8 / "solve_in.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows)); print(len(rows), "prompts, longest", max(len(json.dumps(r)) for r in rows)); print(rows[2]["prompt"][-1]["content"][:1500])
if __name__ == "__main__" and ARG8[0] == "think":
    CH = choices(); OP = json.load(open(O / "e221/pool221.json")); two = lambda m: len({V.K(o) for k in ("c7", "q3first", "q3", "q35") for o in m[k] if o and not V.none(o)}) >= 2
    ids = [("orig", t) for t in LAB if two(OP[t])] + [("style", t) for t in LAB if two(V.VAL[t])] + [("test", t) for t in V.TEST if two(V.TEST[t]) or t in KNOWN]; print(Counter(k for k, _ in ids))
    rows = [{"id": f"{k}|{t}", "messages": thinker8(row_of(k, t), CH[k, t]), "n": 4} for k, t in ids]; import random; random.Random(257).shuffle(rows)
    LM8 = json.load(open(O / "e247/split247lm.json")); own = lambda r: r["id"].split("|")[0] == "orig" or (r["id"].split("|")[0] == "test" and LM8["test"][r["id"].split("|")[1]] >= LM8["cut"])
    for name, part in (("own", [r for r in rows if own(r)]), ("rw", [r for r in rows if not own(r)])): (H8 / f"think_{name}_in.jsonl").write_text("".join(json.dumps(r) + "\n" for r in part)); print(name, len(part), "prompts", dict(Counter(r["id"].split("|")[0] for r in part)))
    (H8 / "think_in.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows)); print(len(rows), "prompts, average characters", sum(len(r["messages"][0]["content"]) for r in rows) // len(rows)); print(rows[0]["messages"][0]["content"])
if __name__ == "__main__" and ARG8[0] == "eval":
    VD = {**json.load(open(O / "e248/verdict248.json")), **json.load(open(O / "e248/verdict248b.json"))}; TB = json.load(open(O / "e214/tb.jsonl.options.json")); FIT = {t: {V.K(TB[t]["options"][KEY8[t][j - 1]]) for j in VD[t[5:]]} for t in KEY8}; FIT = {t: s for t, s in FIT.items() if s}
    store = H8 / "outs257.json"; D = json.load(open(store)) if store.exists() else {}; jobs = [(r["id"], r["id"].split("|")[2], r["texts"]) for p in ARG8[1:] for r in map(json.loads, open(H8 / p)) if r["id"] not in D]
    for (k, *_), o in zip(jobs, g["sandbox_pool"].map(lambda j: [g["collect_outputs"](ROW[j[1]], c) if (c := g["clean_code"](x, ROW[j[1]])) else [] for x in j[2]], jobs)): D[k] = o
    json.dump(D, open(store, "w")); S = {}
    for k, o in D.items(): n, tag, t, j = k.split("|"); S.setdefault(n, {}).setdefault(tag, {}).setdefault(t, []).extend(o)
    def maj(L): c = Counter(V.K(o) for o in L if o and not V.none(o)); return c.most_common(1)[0][0] if c else None
    base = {"orig": {t: POOL[t]["c7"] for t in LAB}, "style": {t: V.VAL[t]["c7"] for t in LAB}, "test": {t: V.TEST[t]["c7"] for t in V.TEST}}; good = lambda tag, t, k: (k in FIT[t]) if tag == "test" else k == V.K(REF2[t]); num8 = lambda L: " ".join(sorted((t[5:] for t in L), key=int)) or "-"
    for n, T in S.items():
        for tag, X in T.items():
            for part, ids in (("all", [t for t in X if (t in FIT if tag == "test" else True)]),) + ((("without the tasks behind the examples", [t for t in X if t not in BEHIND]),) if tag != "test" else ()):
                new = {t for t in ids if good(tag, t, maj(X[t]))}; old = {t for t in ids if good(tag, t, maj(base[tag][t]))}; share = lambda P: sum(sum(good(tag, t, V.K(o)) for o in P[t] if o) / max(len(P[t]), 1) for t in ids) / len(ids)
                print(f"{n} {'reading list' if tag == 'test' else 'labelled, ' + tag}, {part}: {len(ids)} tasks, majority right {len(old)} -> {len(new)} | right programs {share(base[tag]):.1%} -> {share(X):.1%} | better {num8(new - old)} | worse {num8(old - new)}")
            if tag == "test": a = [t for t in KNOWN if t in X]; print(f"{'':8s} like V85 on the {len(a)} affected tasks: {sum(maj(base['test'][t]) == V.K(V.V85[t]) for t in a)} -> {sum(maj(X[t]) == V.K(V.V85[t]) for t in a)}: {num8(t for t in a if maj(X[t]) == V.K(V.V85[t]))}")
if __name__ == "__main__" and ARG8[0] == "direct":  # programs without hidden reasoning (C = with the chosen cards, D = the same prompt without cards); solver: direct257.py
    CH = choices(); lab = [(k, t) for k in ("orig", "style") for t in LAB]; ids = lab + [("test", t) for t in sorted(set(KEY8) | set(KNOWN), key=lambda t: int(t[5:]))]
    plain = lambda row: [{"role": "user", "content": "\n\n".join([g["with_calls"](row), C6.examples(row, 5), g["QWEN3_TASK"].format(entry=row["entry_point"])])}]
    wide = {k: by_lift(v, least=0.1) for k, v in lifts("sheet_q35.jsonl")[0].items()}  # W = with the unsure cards too (labelled tasks where the choice differs), to measure what they do
    rows = [{"id": f"W|{k}|{t}|0", "messages": thinker8(row_of(k, t), wide[k, t]), "n": 8} for k, t in lab if wide[k, t] != CH[k, t]] + [{"id": f"C|{k}|{t}|0", "messages": thinker8(row_of(k, t), CH[k, t]), "n": 8} for k, t in ids] + [{"id": f"D|{k}|{t}|0", "messages": plain(row_of(k, t)), "n": 8} for k, t in ids]
    import random; random.Random(2571).shuffle(rows); (H8 / "direct_in.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows)); print(len(rows), "prompts, longest", max(len(r["messages"][0]["content"]) for r in rows), "characters")
if __name__ == "__main__" and ARG8[0] == "solve2":  # Coder-7B again where the stricter choice (12-24 00:23) shows other cards than its first run; S2 in outs257.json
    L = lifts("sheet_q35.jsonl")[0]; done = [r["id"].split("|") for r in map(json.loads, open(H8 / "solve_in.jsonl"))]; rows = []; same = none = 0; kinds = {}
    for _, k, t, _ in done:
        a, b = by_lift(L[k, t], least=0.1, sure=2), by_lift(L[k, t]); same += a == b; none += a != b and not b; kinds[f"{k}|{t}"] = "same" if a == b and b else "none" if not b else "new"
        if a != b and b: rows.append({"id": f"S2|{k}|{t}|0", "prompt": coder8(row_of(k, t), b), "n": 40})
    import random; random.Random(2572).shuffle(rows); (H8 / "kinds257.json").write_text(json.dumps(kinds)); (H8 / "solve2_in.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows)); print(len(rows), "prompts;", same, "descriptions keep their cards,", none, "get none now", dict(Counter(r["id"].split("|")[1] for r in rows)))
