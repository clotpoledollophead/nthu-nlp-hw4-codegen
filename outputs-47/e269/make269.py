"""E269: programs by Qwen3-8B and Qwen3.5-9B with the rule cards that were chosen from the difference between the results in dispute (E268, E265) instead of from the description alone (E257). For every disputed task the
cards of all its pairs are put together (at most three, the ones named most often first). E = with these cards, D = the same prompt without cards; the description itself stays word for word. direct = without thinking,
8 programs each (direct257.py); think = in thinking mode, 4 each (worker.py). Usage: make269.py direct|think -> direct_in.jsonl | think_in.jsonl. Written with Claude."""
import os, sys; MODE9 = sys.argv[1]; sys.argv = [sys.argv[0], "none"]; H69 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H69, "../e268")); os.chdir(os.path.join(H69, "../e268"))
from choose268 import *
import common216 as CM, random
def task_cards():
    """{(set, task): cards}: for every card the highest share of answers that named it for one pair of the task; at least one half, the three highest."""
    F = {}
    for path in (f"{H6_}/choose_q35.jsonl", f"{H69}/../e265/choose_q35.jsonl"):
        part = {}
        for r in map(json.loads, open(path)) if os.path.exists(path) else ():
            k, o = r["id"].rsplit("|", 1); ids = list(range(len(C6))); ids = ids if o == "vo" else ids[::-1]; f = part.setdefault(k, Counter())
            for x in r["texts"]:
                c = read6(x, len(C6))
                if c is not None: f.update(ids[i] for i in c[:TWO6]); f["n"] += 1
        for k, f in part.items():
            d = F.setdefault(tuple(k.split("|")[:2]), {})
            for i, n in f.items():
                if i != "n": d[i] = max(d.get(i, 0), n / f["n"])
    return {k: sorted(sorted((i for i in d if d[i] >= .5), key=lambda i: -d[i])[:3]) for k, d in F.items()}
def solver(row, ids): return [{"role": "user", "content": "\n\n".join([g["with_calls"](row), CM.examples(row, 5)] + ([block6(ids, C6) + "\n" + FIRM] if ids else []) + [g["QWEN3_TASK"].format(entry=row["entry_point"])])}]
if __name__ == "__main__":
    CH = task_cards(); json.dump({"|".join(k): v for k, v in CH.items()}, open(f"{H69}/cards269.json", "w")); names = [n for n, *_ in C6]; rows = []; n9 = {"direct": 8, "think": 4}[MODE9]
    for (w, t), ids in CH.items():
        if ids: rows.append({"id": f"E|{w}|{t}|0", "messages": solver(row_of(w, t), ids), "n": n9})
        if MODE9 == "direct": rows.append({"id": f"D|{w}|{t}|0", "messages": solver(row_of(w, t), []), "n": n9})
    random.Random(269).shuffle(rows); open(f"{H69}/{MODE9}_in.jsonl", "w").write("".join(json.dumps(r) + "\n" for r in rows)); print(len(CH), "tasks", dict(Counter(w for w, _ in CH)), "| cards per task", dict(sorted(Counter(map(len, CH.values())).items())), "|", len(rows), "prompts, longest", max(len(r["messages"][0]["content"]) for r in rows))
    for t in "26 104 106 387 534 951 128 143 218 243 374 391 411 452 490 652 709 838 857 899 906 907".split():
        if ("test", "MBPP/" + t) in CH: print("  ", t, ", ".join(names[i] for i in CH["test", "MBPP/" + t]) or "none")
    print(next(r for r in rows if r["id"].startswith("E|test"))["messages"][0]["content"][-2600:])
