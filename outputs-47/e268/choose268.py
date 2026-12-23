"""E268: the rule cards for a comparison are chosen from the difference between the two results. Weakness of E257's sheets: the model has to guess from the description alone which of 40 rules matters, and it is unsure exactly
where the rule decides ("[{id:{name:value}},...]": written format 0.22; "(key,distinct_values...,count)": three dots 0.09). Here it sees both results, says at which point they differ, quotes the phrase that decides this point
and names the rules that speak about it. Same question for every pair; both orders of the results, the second one with the rules in reversed order.
Usage: choose268.py make -> choose_in.jsonl;   choose268.py read OUT.jsonl -> cards268.json {pair: [card numbers]} and how often the known deciding card was found. Written with Claude."""
import os, sys; ARG6 = [os.path.abspath(a) if a.endswith(".jsonl") else a for a in sys.argv[1:]]; sys.argv = [sys.argv[0], "none"]; H6_ = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(H6_, "../e258")); sys.path.insert(0, os.getcwd())
from ask258 import *
sys.path.insert(0, H6_); from common268 import *
HP = Path(H6_); TWO6 = 2; C6 = cards(C2)
def rules(order): return "\n".join(f"{j + 1}. {C6[i][0].capitalize()}: {C6[i][1]}" for j, i in enumerate(order))
END6 = """First say in one short sentence at which point the two results differ (for example: one item more or less, a list instead of a single value, another order, names instead of values, counting from 0 or from 1). Then quote the phrase of the description that decides this point.
Then name the rules that say which of the two results is meant at exactly this point, at most two, the most fitting one first. A rule counts only if the description contains such a phrase and the two results differ in what the rule says.

End with one line in the form
Rules: 4, 12
or, if none of the rules says anything about this point,
Rules: none"""
def question6(row, k, order):
    x = question9(row, k, order, None, "short"); x = x[:x.index("Which result does what the description says?")] if "Which result does what the description says?" in x else x; ids = list(range(len(C6))); ids = ids if order == "vo" else ids[::-1]
    return x.rstrip() + "\n\nIn this collection of descriptions some phrases have a fixed meaning. These are the rules:\n\n" + rules(ids) + "\n\n" + END6, ids
KNOWN6 = {**{("lab", t): {n} for t, n in FIT2.items()}, ("test", "128"): {"plural"}, ("test", "143"): {"special case"}, ("test", "218"): {"number of steps"}, ("test", "243"): {"three dots", "written format"}, ("test", "374"): {"duplicates"}, ("test", "391"): {"written format"},
          ("test", "452"): {"order of the arguments"}, ("test", "652"): {"position by position"}, ("test", "709"): {"count for each"}, ("test", "838"): {"number of steps"}, ("test", "857"): {"one result per item", "unchanged result"}, ("test", "906"): {"plural"}, ("test", "907"): {"named kind of number"}, ("test", "534"): {"match and position"}, ("test", "490"): {"distinct values", "duplicates"}}
if __name__ == "__main__" and ARG6[0] == "make":
    rows = []
    for k in P9:
        w, t, _ = k.split("|")
        if k not in T9: continue
        for o in ("vo", "ov"): q, ids = question6(row_of(w, t), k, o); rows.append({"id": f"{k}|{o}", "n": 2, "messages": [{"role": "user", "content": q}]})
    (HP / "choose_in.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows)); print(len(rows), "questions, longest", max(len(r["messages"][0]["content"]) for r in rows), "characters"); print(rows[0]["messages"][0]["content"][:900]); print("..."); print(rows[0]["messages"][0]["content"][-1500:])
if __name__ == "__main__" and ARG6[0] == "read":
    names = [n for n, *_ in C6]; F6, bad = {}, 0
    for r in map(json.loads, open(ARG6[1])):
        k, o = r["id"].rsplit("|", 1); ids = list(range(len(C6))); ids = ids if o == "vo" else ids[::-1]; F6.setdefault(k, Counter())
        for x in r["texts"]:
            c = read6(x, len(C6))
            if c is None: bad += 1; continue
            F6[k].update(ids[i] for i in c[:TWO6]); F6[k]["n"] += 1
    CH6 = {k: [i for i, n in sorted(((i, n) for i, n in f.items() if i != "n"), key=lambda z: -z[1]) if n * 2 >= f["n"]][:TWO6] for k, f in F6.items() if f["n"]}; json.dump(CH6, open(HP / "cards268.json", "w"))
    print(len(CH6), "pairs, unreadable answers", bad, "| cards per pair", dict(sorted(Counter(len(v) for v in CH6.values()).items()))); OLD6 = choices(quiet=True)
    for part in ("lab", "test"):
        hit, old, lines = [], [], []
        for k, c in CH6.items():
            w, t, _ = k.split("|"); want = KNOWN6.get(("test" if w == "test" else "lab", t[5:]))
            if want is None or (w == "test") != (part == "test"): continue
            a, b = {names[i] for i in c}, {names[i] for i in OLD6[w, t]}; hit.append(bool(a & want)); old.append(bool(b & want)); lines.append(f"{w} {k.split('|', 1)[1][5:]}: {', '.join(names[i] + ' ' + str(F6[k][i]) for i in c) or 'none'}{'' if a & want else '   <- wanted ' + '/'.join(sorted(want))}")
        print(f"== {part}: the deciding card is among the chosen ones in {sum(hit)} of {len(hit)} pairs (E257's sheets: {sum(old)})"); print("\n".join("   " + x for x in lines[:60]))
    print("how often:", ", ".join(f"{names[i]} {n}" for i, n in Counter(i for v in CH6.values() for i in v).most_common()))
