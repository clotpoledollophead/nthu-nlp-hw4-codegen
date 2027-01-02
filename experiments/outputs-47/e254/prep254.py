"""E254: the comparison questions of E242c with the general rules of E252 (the same text for every question). Writes rules_test.jsonl (375 pairs, both orders) and rules_lab.jsonl (107 pairs, both orders). Written with Claude."""
import sys; sys.argv = sys.argv[:1]; sys.path[:0] = ["../e252", "../e251", "../e216", "../e213"]
from prep252 import *
E2 = O / "e242"; MARK = "Compare both results with the description, phrase by phrase."
for out, files in (("rules_test.jsonl", ("test_rw.jsonl", "test_all.jsonl")), ("rules_lab.jsonl", ("lab_all.jsonl",))):
    done = {json.loads(l)["id"] for p in {"rules_test.jsonl": ("short_rw_q35.jsonl", "short_all_q35.jsonl"), "rules_lab.jsonl": ("short_lab_q35.jsonl",)}[out] for l in open(E2 / p)}; rows = []
    for r in (json.loads(l) for p in files for l in open(E2 / p)):
        if r["id"] not in done: continue
        x = r["messages"][0]["content"]; assert x.count(MARK) == 1; rows.append({"id": r["id"], "messages": [{"role": "user", "content": x.replace(MARK, block(RULES_A).replace(HEAD2.strip(), "Rules for reading the descriptions of this collection (use the ones that apply):") + "\n\n" + MARK)}]})
    (Path("..") / "e254" / out).write_text("".join(json.dumps(r) + "\n" for r in rows)); print(out, len(rows), "questions of", len(done), "answered ones, longest", max(len(r["messages"][0]["content"]) for r in rows), "characters")
print(rows[0]["messages"][0]["content"][:900]); print("..."); print(rows[0]["messages"][0]["content"][-1300:])
