"""E276, step 1: the comparison questions of E268 (results only, the chosen rule cards) for the pairs of E265: the first three results of the learned vote for every disputed task in the short wording and for the labelled tasks.
Usage: ask276.py -> j_in.jsonl; then judge258.py new j_in.jsonl j276.jsonl 2 900 HUB REV. Written with Claude."""
import os, sys; sys.argv = [sys.argv[0], "none"]; HJ = os.path.dirname(os.path.abspath(__file__)); H8J = os.path.join(HJ, "../e268"); os.chdir(H8J); sys.path.insert(0, H8J)
from ask268 import *
if __name__ == "__main__":
    PR, TY, CH = (json.load(open(O / f"e265/{n}265.json")) for n in ("pairs", "typed", "cards")); T9.update(TY); rows = []
    for k in PR:
        w, t, _ = k.split("|"); ids = CH.get(k, []); rows += [{"id": f"{k}|{o}", "messages": [{"role": "user", "content": head(row_of(w, t), k, o, ids) + "\n\n" + (LONG8 if ids else LONG8.replace(OPEN_RULES, OPEN))}]} for o in ("vo", "ov")]
    open(f"{HJ}/j_in.jsonl", "w").write("".join(json.dumps(r) + "\n" for r in rows)); print(len(PR), "pairs,", sum(bool(CH.get(k)) for k in PR), "with rules;", len(rows), "questions"); print(rows[0]["messages"][0]["content"])
