"""E256, step 2: the comparison questions of E242c with the rule cards that the model itself chose for the description, instead of no rules or all 25. Since 12-23 23:55 (before any answer of this step) the cards are
those of E257: one case per card, chosen in one question (make257.py), because one catch-all rule of the first version was chosen for 86% of the descriptions. Usage: prep256.py judge -> cards_test.jsonl (750) and
cards_lab.jsonl (214). Written with Claude."""
import os, sys; ARG7 = sys.argv[1:]; sys.argv = [sys.argv[0], "none"]; sys.path.insert(0, "../e257"); from make257 import *
H6 = Path(__file__).resolve().parent; E2 = O / "e242"; MARK = "Compare both results with the description, phrase by phrase."; F6, _ = frequencies(best_files())
if ARG7[0] == "judge":
    for out, files, answered in (("cards_test.jsonl", ("test_rw.jsonl", "test_all.jsonl"), ("short_rw_q35.jsonl", "short_all_q35.jsonl")), ("cards_lab.jsonl", ("lab_all.jsonl",), ("short_lab_q35.jsonl",))):
        done = {json.loads(l)["id"] for p in answered for l in open(E2 / p)}; rows = []; n = Counter()
        for r in (json.loads(l) for p in files for l in open(E2 / p)):
            if r["id"] not in done: continue
            tag, t = r["id"].split("|")[:2]; ids = chosen(F6[tag, t]); n[len(ids)] += 1; x = r["messages"][0]["content"]; assert x.count(MARK) == 1
            rows.append({"id": r["id"], "messages": [{"role": "user", "content": x.replace(MARK, block2(ids) + "\n\n" + MARK)}]})
        (H6 / out).write_text("".join(json.dumps(r) + "\n" for r in rows)); print(out, len(rows), "questions; rules shown", dict(sorted(n.items())), "longest", max(len(r["messages"][0]["content"]) for r in rows))
