"""E268, step 2: the comparison without hidden reasoning, with the cards that were chosen from the difference between the two results (cards268.json); only pairs with at least one chosen card. Results only: showing the two
programs made the judge much worse (E260: separation 0.80 against 0.96). The note about tuples and sets is marked as a note and shown only where it matters. The same text for every pair, both orders.
Usage: ask268.py -> j_in_test.jsonl, j_in_lab.jsonl; then judge258.py new IN OUT 2 900 HUB REV. Written with Claude."""
import os, sys; sys.argv = [sys.argv[0], "none"]; H8_ = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(H8_, "../e258")); sys.path.insert(0, os.getcwd())
from ask258 import *
sys.path.insert(0, H8_); from common268 import *
C6 = cards(C2); CUT_ = "\n\n" + HOW["long"].split("\n")[0]
def head(row, k, order, ids):
    """Description, results of both programs, the note if needed, the chosen cards."""
    x = question9(row, k, order, None, "long"); i = x.index(HOW["long"].split("\n")[0][:60]); return "\n\n".join([x[:i].rstrip()] + [n for n in [note(T9[k])] if n] + ([block6(ids, C6)] if ids else []))
LONG8 = f"""Compare both results with the description, phrase by phrase. A result is not correct if it breaks something that the description says (what is computed or counted, which items, which order, which format, a special case), or if it is wrong when you work out the call.
{OPEN_RULES}
Settle each point once.

{END}"""
if __name__ == "__main__":
    CH8 = {k: v for k, v in json.load(open(os.path.join(H8_, "cards268.json"))).items() if v}
    for part in ("test", "lab"):
        rows = []
        for k, ids in CH8.items():
            w, t, _ = k.split("|")
            if k in T9 and (w == "test") == (part == "test"): rows += [{"id": f"{k}|{o}", "messages": [{"role": "user", "content": head(row_of(w, t), k, o, ids) + "\n\n" + LONG8}]} for o in ("vo", "ov")]
        open(os.path.join(H8_, f"j_in_{part}.jsonl"), "w").write("".join(json.dumps(r) + "\n" for r in rows)); print(part, len(rows), "questions, longest", max((len(r["messages"][0]["content"]) for r in rows), default=0))
    print(rows[-1]["messages"][0]["content"])
