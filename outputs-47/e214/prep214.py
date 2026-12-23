"""E214 (12-23): a thinking model chooses between the results that the candidate programs returned, with one general prompt for every task (no test-specific text). For every task whose
programs disagree: the description, the calls and up to 6 different results as options, in a new random order for every question (against position bias).
Usage: prep214.py test|val|known|vague OUT.jsonl QUESTIONS_PER_TASK. The options and their order are saved next to OUT as OUT.options.json. Written with Claude."""
import random, sys
sys.path.insert(0, "../e213"); from common213 import *
from collections import Counter
import schemes213 as V
ASK = """{task}

Several programmers read this description and wrote the function. Their programs returned different results. At most one option is what the author of the description wants.

{options}

Decide which option fits the description. Go through it phrase by phrase and check every option against each phrase: what is counted or compared, which argument is which, what is returned (everything that is asked for, in the written format, one value or a list), order, repeated items and special cases. Every phrase was put there for a reason, so an option that ignores a phrase is wrong, even if it looks more usual. Tuples and sets are shown as lists.

End with one line: "Answer: X", where X is the letter of the option."""
def options(m, most=6):
    w, first = Counter(), {}
    for name, x in (("c7", 1), ("q3", 10), ("q3first", 10), ("q35", 10)):
        for o in m[name]:
            if o and not V.none(o): k = V.K(o); w[k] += x; first.setdefault(k, o)
    return [first[k] for k, c in w.most_common(most) if c >= 2]
def short(v, n=330): s = json.dumps(v, ensure_ascii=False) if not isinstance(v, str) else repr(v); return s if len(s) <= n else s[:n * 2 // 3] + " ... " + s[-n // 3:]
def question(row, opts, order):
    calls = [f"{row['entry_point']}{s if s.endswith(',)') is False else s[:-2] + ')'}" for s in row["inputs"]][:5]; lines = []
    for letter, i in zip("ABCDEF", order): lines += [f"Option {letter}:"] + [f"  {g['shorten'](c, 300)} -> {short(o)}" for c, o in zip(calls, opts[i])]
    return [{"role": "user", "content": ASK.format(task=row["prompt"].split("\n\nIt will be called")[0], options="\n".join(lines))}]
if __name__ == "__main__":
    kind, out, n = sys.argv[1], Path(sys.argv[2]), int(sys.argv[3]); random.seed(2026)
    if kind in ("test", "known"): pool = {t: m for t, m in V.TEST.items() if kind == "test" or t in KNOWN}; rows = ROW
    else: pool, rows = V.VAL, VAL
    P, Q = [], {}
    for t, m in pool.items():
        o = options(m)
        if len(o) < 2: continue
        Q[t] = dict(options=o, orders=[])
        for k in range(n): order = list(range(len(o))); random.shuffle(order); Q[t]["orders"].append(order); P.append({"id": f"J|{t}|{k}", "messages": question(rows[t], o, order), "n": 1})
    out.write_text("".join(json.dumps(x) + "\n" for x in P)); json.dump(Q, open(str(out) + ".options.json", "w")); print(kind, len(pool), "tasks,", len(Q), "with different results,", len(P), "questions; options per task", Counter(len(q["options"]) for q in Q.values())); print(P[0]["messages"][0]["content"])
